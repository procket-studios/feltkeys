package app.feltkeys;

import android.app.PendingIntent;
import android.content.*;
import android.content.pm.*;
import android.webkit.*;
import android.widget.Toast;
import java.io.*;
import java.net.*;
import java.nio.file.Files;
import java.util.Arrays;
import java.util.concurrent.*;
import org.json.*;

/** Finds a newer release in the private GitHub repository and hands it to Android's installer. The only code that uses the network. */
public class Updater {
  static final String API = "https://api.github.com/", REPO = "procket-studios/feltkeys";
  final Main app;
  final ExecutorService work = Executors.newSingleThreadExecutor();
  String apk, found; // the newer release, once there is one

  Updater(Main a) { app = a; }

  // Kept out of Android's cloud backup, and never handed back to the page.
  File keyFile() { return new File(app.getNoBackupFilesDir(), "update-key"); }

  @JavascriptInterface public boolean hasKey() { return keyFile().exists(); }
  @JavascriptInterface public boolean saveKey(String k) {
    if (!k.trim().matches("\\w{20,255}")) return false;
    try { Files.write(keyFile().toPath(), k.trim().getBytes("UTF-8")); return true; } catch (IOException e) { return false; }
  }
  @JavascriptInterface public String version() {
    try { return app.getPackageManager().getPackageInfo(app.getPackageName(), 0).versionName; } catch (PackageManager.NameNotFoundException e) { return "0"; }
  }

  // asked: the user pressed the button, so say what went wrong. The check on opening stays quiet.
  @JavascriptInterface public void check(final boolean asked) {
    if (!hasKey()) return;
    work.execute(new Runnable() { @Override public void run() {
      try {
        HttpURLConnection c = open(API + "repos/" + REPO + "/releases/latest", key(), "application/vnd.github+json");
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        try (InputStream in = c.getInputStream()) { copy(in, o, 0); }
        JSONObject r = new JSONObject(o.toString("UTF-8"));
        String v = r.getString("tag_name").replaceFirst("^v", "");
        JSONArray a = r.getJSONArray("assets");
        apk = null;
        for (int i = 0; i < a.length(); i++) if (a.getJSONObject(i).getString("name").endsWith(".apk")) apk = a.getJSONObject(i).getString("url");
        if (apk != null && apk.startsWith(API) && newer(v, version())) { found = v; say("new", v); }
        else say("ok", "You have the latest version.");
      } catch (IOException | JSONException e) { if (asked) say("error", why(e)); }
    }});
  }

  @JavascriptInterface public void update() {
    work.execute(new Runnable() { @Override public void run() {
      if (apk == null) return;
      File f = new File(app.getCacheDir(), "update.apk");
      try {
        say("busy", "Downloading…");
        HttpURLConnection c = open(apk, key(), "application/octet-stream");
        try (InputStream in = c.getInputStream(); OutputStream o = new FileOutputStream(f)) { copy(in, o, c.getContentLength()); }
        if (!ours(f)) { say("error", "That download is not a genuine Feltkeys update, so it was not opened."); return; }
        install(f);
        say("new", found);
      } catch (IOException e) { say("error", why(e)); }
      finally { f.delete(); }
    }});
  }

  boolean ours(File f) {
    PackageManager pm = app.getPackageManager();
    try {
      PackageInfo n = pm.getPackageArchiveInfo(f.getPath(), PackageManager.GET_SIGNATURES), me = pm.getPackageInfo(app.getPackageName(), PackageManager.GET_SIGNATURES);
      return n != null && n.packageName.equals(me.packageName) && n.versionCode > me.versionCode
          && n.signatures != null && n.signatures.length > 0 && Arrays.equals(n.signatures, me.signatures);
    } catch (PackageManager.NameNotFoundException e) { return false; }
  }

  void install(File f) throws IOException {
    PackageInstaller pi = app.getPackageManager().getPackageInstaller();
    PackageInstaller.SessionParams p = new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
    p.setAppPackageName(app.getPackageName());
    try (PackageInstaller.Session s = pi.openSession(pi.createSession(p))) {
      try (OutputStream o = s.openWrite("feltkeys", 0, f.length())) { Files.copy(f.toPath(), o); s.fsync(o); }
      // Android adds its answer to this intent, so from Android 12 it has to be marked mutable.
      int flags = PendingIntent.FLAG_UPDATE_CURRENT | (android.os.Build.VERSION.SDK_INT >= 31 ? PendingIntent.FLAG_MUTABLE : 0);
      s.commit(PendingIntent.getBroadcast(app, 0, new Intent(app, Answer.class), flags).getIntentSender());
    }
  }

  /** Android's answer: first "ask the user", then how it went. */
  public static class Answer extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) {
      int s = i.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
      if (s == PackageInstaller.STATUS_PENDING_USER_ACTION) c.startActivity(((Intent) i.getParcelableExtra(Intent.EXTRA_INTENT)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
      else if (s != PackageInstaller.STATUS_SUCCESS && s != PackageInstaller.STATUS_FAILURE_ABORTED) Toast.makeText(c, "Android could not install the update. " + i.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE), Toast.LENGTH_LONG).show();
    }
  }

  String key() throws IOException { return new String(Files.readAllBytes(keyFile().toPath()), "UTF-8"); }

  void copy(InputStream in, OutputStream o, int size) throws IOException {
    byte[] b = new byte[65536];
    long done = 0, shown = 0;
    for (int n; (n = in.read(b)) > 0; ) {
      o.write(b, 0, n);
      done += n;
      if (size > 0 && done * 100 / size >= shown + 5) say("busy", "Downloading " + (shown = done * 100 / size) + "%");
    }
  }

  void say(final String kind, final String text) {
    app.ui.post(new Runnable() { @Override public void run() {
      if (!app.isDestroyed()) app.web.evaluateJavascript("feltUpdate('" + kind + "'," + JSONObject.quote(text) + ")", null);
    }});
  }

  static class Refused extends IOException { final int code; Refused(int c) { super("HTTP " + c); code = c; } }

  static String why(Exception e) {
    int c = e instanceof Refused ? ((Refused) e).code : 0;
    return c == 401 ? "GitHub did not accept the key. It may have expired: make a new one and paste it here."
        : c == 403 || c == 404 ? "This key cannot see the Feltkeys releases. It needs read access to Contents."
        : c > 0 ? "GitHub is having trouble. Try again later." : "Could not reach GitHub. Check your internet connection.";
  }

  // Follows redirects by hand: downloads move to another host, which must not be given the key.
  static HttpURLConnection open(String url, String key, String accept) throws IOException {
    URL u = new URL(url);
    for (int i = 0; i < 5; i++) {
      HttpURLConnection c = (HttpURLConnection) u.openConnection();
      c.setInstanceFollowRedirects(false);
      c.setConnectTimeout(15000);
      c.setReadTimeout(30000);
      c.setRequestProperty("Accept", accept);
      c.setRequestProperty("User-Agent", "Feltkeys");
      if (key != null) c.setRequestProperty("Authorization", "Bearer " + key);
      int s = c.getResponseCode();
      if (s == 200) return c;
      String to = c.getHeaderField("Location");
      c.disconnect();
      if (s < 300 || s > 399 || to == null) throw new Refused(s);
      URL n = new URL(u, to);
      if (!n.getProtocol().equals(u.getProtocol())) throw new IOException("Insecure redirect");
      if (!n.getAuthority().equals(u.getAuthority())) key = null;
      u = n;
    }
    throw new IOException("Too many redirects");
  }

  // 2.10 is newer than 2.9
  static boolean newer(String a, String b) {
    String[] x = a.split("\\."), y = b.split("\\.");
    for (int i = 0; i < Math.max(x.length, y.length); i++) {
      int d = part(x, i) - part(y, i);
      if (d != 0) return d > 0;
    }
    return false;
  }
  static int part(String[] v, int i) { try { return i < v.length ? Integer.parseInt(v[i]) : 0; } catch (NumberFormatException e) { return 0; } }
}
