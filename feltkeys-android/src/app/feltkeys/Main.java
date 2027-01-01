package app.feltkeys;

import android.Manifest;
import android.app.Activity;
import android.content.*;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.content.res.Configuration;
import android.media.AudioDeviceInfo;
import android.media.AudioManager;
import android.media.midi.*;
import android.net.Uri;
import android.os.*;
import android.view.*;
import android.webkit.*;
import java.io.*;
import java.util.*;

public class Main extends Activity {
  static final String HOST = "feltkeys.local";
  WebView web;
  PermissionRequest micAsk;
  ValueCallback<Uri[]> fileAsk;
  MidiManager midi;
  final Map<Integer, MidiDevice> open = new HashMap<>();
  final Set<Integer> opening = new HashSet<>();
  final Map<Integer, MidiInputPort> outs = new java.util.concurrent.ConcurrentHashMap<>(); // pianos that can play for us
  final Handler ui = new Handler(Looper.getMainLooper());

  @Override protected void onCreate(Bundle b) {
    super.onCreate(b);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    setVolumeControlStream(AudioManager.STREAM_MUSIC);
    web = new WebView(this);
    setContentView(web);
    WebSettings s = web.getSettings();
    s.setJavaScriptEnabled(true);
    s.setDomStorageEnabled(true);
    s.setMediaPlaybackRequiresUserGesture(false);
    s.setAllowFileAccess(false);
    s.setBlockNetworkLoads(true); // the page itself stays offline; only Updater uses the network
    web.addJavascriptInterface(this, "FeltNative");
    web.addJavascriptInterface(new Updater(this), "FeltUpdate");
    web.setWebViewClient(new WebViewClient() {
      // A made-up https host served from the app's own files: the microphone needs a secure page.
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        if (!HOST.equals(r.getUrl().getHost())) return null;
        String p = r.getUrl().getPath().substring(1);
        try {
          return new WebResourceResponse(mime(p), p.endsWith("html") || p.endsWith("js") ? "utf-8" : null, getAssets().open(p));
        } catch (IOException e) {
          return new WebResourceResponse("text/plain", "utf-8", 404, "Not found", new HashMap<String, String>(), new ByteArrayInputStream(new byte[0]));
        }
      }
      public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
        if (HOST.equals(r.getUrl().getHost())) return false;
        try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (ActivityNotFoundException e) { }
        return true;
      }
    });
    web.setWebChromeClient(new WebChromeClient() {
      @Override public void onPermissionRequest(PermissionRequest r) {
        if (!HOST.equals(r.getOrigin().getHost()) || !Arrays.asList(r.getResources()).contains(PermissionRequest.RESOURCE_AUDIO_CAPTURE)) { r.deny(); return; }
        micAsk = r;
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) answerMic(true);
        else requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, 1);
      }
      @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
        if (fileAsk != null) fileAsk.onReceiveValue(null);
        fileAsk = cb;
        // Any type: many file managers do not label .mid files as MIDI.
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*");
        try { startActivityForResult(i, 2); } catch (ActivityNotFoundException e) { fileAsk = null; return false; }
        return true;
      }
    });
    bars(getResources().getConfiguration());
    web.loadUrl("https://" + HOST + "/index.html");
  }

  static String mime(String p) {
    return p.endsWith("html") ? "text/html" : p.endsWith("js") ? "text/javascript" : p.endsWith("mp3") ? "audio/mpeg" : p.endsWith("webp") ? "image/webp" : p.endsWith("jpg") ? "image/jpeg" : "font/woff2";
  }

  void answerMic(boolean ok) {
    if (micAsk == null) return;
    if (ok) micAsk.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE}); else micAsk.deny();
    micAsk = null;
  }
  @Override public void onRequestPermissionsResult(int code, String[] p, int[] g) {
    answerMic(g.length > 0 && g[0] == PackageManager.PERMISSION_GRANTED);
  }
  @Override protected void onActivityResult(int code, int result, Intent d) {
    if (code != 2 || fileAsk == null) return;
    fileAsk.onReceiveValue(result == RESULT_OK && d != null && d.getData() != null ? new Uri[]{d.getData()} : null);
    fileAsk = null;
  }

  // Landscape hides the system bars so the keyboard fills the screen.
  void bars(Configuration c) {
    web.setSystemUiVisibility(c.orientation == Configuration.ORIENTATION_LANDSCAPE
        ? View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
        : night ? 0 : 0x2010); // dark icons on the light status and navigation bars (the second flag is newer than the SDK used here)
  }
  @Override public void onConfigurationChanged(Configuration c) { super.onConfigurationChanged(c); bars(c); }
  @Override public void onBackPressed() { if (web.canGoBack()) web.goBack(); else super.onBackPressed(); }
  @Override protected void onPause() { send(176, 64, 0); send(176, 123, 0); super.onPause(); web.onPause(); }
  @Override protected void onResume() { super.onResume(); web.onResume(); }
  @Override protected void onDestroy() {
    if (midi != null) midi.unregisterDeviceCallback(watch);
    for (MidiDevice d : open.values()) try { d.close(); } catch (IOException e) { }
    web.destroy();
    super.onDestroy();
  }

  boolean night = true;
  // the page's own background for the bars around it
  @JavascriptInterface public void paint(final String bg, final boolean on) {
    ui.post(new Runnable() { @Override public void run() {
      night = on;
      int c = android.graphics.Color.parseColor(bg);
      getWindow().setStatusBarColor(c);
      getWindow().setNavigationBarColor(c);
      bars(getResources().getConfiguration());
    }});
  }

  // 0 follows the phone, 1 portrait, 2 landscape
  @JavascriptInterface public void turn(final int way) {
    ui.post(new Runnable() { @Override public void run() {
      setRequestedOrientation(way == 2 ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE : way == 1 ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
    }});
  }

  // MIDI keyboards over USB: Android's web view has no MIDI, so pass the notes in.
  final MidiManager.DeviceCallback watch = new MidiManager.DeviceCallback() {
    @Override public void onDeviceAdded(MidiDeviceInfo i) { connect(i); }
    @Override public void onDeviceRemoved(MidiDeviceInfo i) { open.remove(i.getId()); opening.remove(i.getId()); if (outs.remove(i.getId()) != null && outs.isEmpty()) web.evaluateJavascript("feltMidiOut('')", null); if (open.isEmpty()) state("MIDI keyboard unplugged."); }
  };
  @JavascriptInterface public void midi() {
    ui.post(new Runnable() { @Override public void run() {
      if (midi == null) {
        if (!getPackageManager().hasSystemFeature(PackageManager.FEATURE_MIDI)) { state("This phone does not support MIDI keyboards."); return; }
        midi = (MidiManager) getSystemService(MIDI_SERVICE);
        midi.registerDeviceCallback(watch, ui);
      }
      if (open.isEmpty()) state("No MIDI keyboard found yet. Plug it in by USB and it will connect.");
      else state("MIDI keyboard connected. Play when ready.");
      for (MidiDeviceInfo i : midi.getDevices()) connect(i);
    }});
  }
  void connect(final MidiDeviceInfo i) {
    if (i.getOutputPortCount() == 0 || !opening.add(i.getId())) return;
    midi.openDevice(i, new MidiManager.OnDeviceOpenedListener() { @Override public void onDeviceOpened(MidiDevice d) {
      MidiOutputPort p = d == null ? null : d.openOutputPort(0);
      if (p == null) { opening.remove(i.getId()); state("That MIDI keyboard could not be opened. Unplug it and try again."); return; }
      open.put(i.getId(), d);
      p.connect(new Notes());
      MidiInputPort in = i.getInputPortCount() > 0 ? d.openInputPort(0) : null;
      if (in != null) {
        outs.put(i.getId(), in);
        Bundle b = i.getProperties();
        web.evaluateJavascript("feltMidiOut(" + org.json.JSONObject.quote(b.getString(MidiDeviceInfo.PROPERTY_MANUFACTURER, "") + " " + b.getString(MidiDeviceInfo.PROPERTY_NAME, "keyboard")) + ")", null);
      }
      state("MIDI keyboard connected. Play when ready.");
    }}, ui);
  }
  // the preview, played by the connected piano itself
  @JavascriptInterface public void send(int a, int b, int c) {
    byte[] m = {(byte) a, (byte) b, (byte) c};
    for (MidiInputPort p : outs.values()) try { p.send(m, 0, 3); } catch (IOException e) { }
  }
  // Full volume before a preview. A digital piano on USB can also be the phone's loudspeaker, and Android remembers a separate, often low, volume for it.
  // Only for pianos, never for headphones.
  @JavascriptInterface public void loud() {
    byte[] master = {(byte) 0xF0, 0x7F, 0x7F, 4, 1, 0x7F, 0x7F, (byte) 0xF7};
    for (MidiInputPort p : outs.values()) try { p.send(master, 0, master.length); } catch (IOException e) { }
    send(176, 7, 127); send(176, 11, 127);
    AudioManager a = (AudioManager) getSystemService(AUDIO_SERVICE);
    for (AudioDeviceInfo d : a.getDevices(AudioManager.GET_DEVICES_OUTPUTS))
      if ((d.getType() == 11 || d.getType() == 22) && String.valueOf(d.getProductName()).matches("(?i).*(yamaha|piano|p-?\\d{2,3}|roland|kawai|casio|korg).*")) // 11, 22: USB sound
        try { a.setStreamVolume(AudioManager.STREAM_MUSIC, a.getStreamMaxVolume(AudioManager.STREAM_MUSIC), AudioManager.FLAG_SHOW_UI); } catch (SecurityException e) { } // refused in Do Not Disturb
  }
  void state(String t) { web.evaluateJavascript("feltMidiState('" + t + "')", null); }

  class Notes extends MidiReceiver {
    int status, first = -1;
    final long[] struck = new long[128]; // with two sounds layered, some pianos send every note twice, at the same moment. Do not wait for the key to come up: many pianos repeat a key without saying so
    @Override public void onSend(byte[] m, int off, int n, long t) {
      for (int k = off; k < off + n; k++) {
        int x = m[k] & 255;
        if (x >= 248) continue;
        if (x >= 128) { status = x; first = -1; continue; }
        int kind = status >> 4;
        if (kind < 8 || kind == 15) continue;
        if (kind == 12 || kind == 13) continue;
        if (first < 0) { first = x; continue; }
        final int note = first, vel = x;
        first = -1;
        if (kind != 9 || vel == 0) continue;
        long at = t == 0 ? System.nanoTime() : t;
        boolean twin = struck[note] != 0 && Math.abs(at - struck[note]) < 25000000L;
        struck[note] = at;
        if (!twin) ui.post(new Runnable() { @Override public void run() { web.evaluateJavascript("feltMidi(" + note + "," + vel + ")", null); } });
      }
    }
  }
}
