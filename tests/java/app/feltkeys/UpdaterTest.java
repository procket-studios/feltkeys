package app.feltkeys;

import com.sun.net.httpserver.*;
import java.net.*;
import java.util.*;

// Run with tests/updater.sh. Version order, and that the key goes to GitHub but never to the download host.
public class UpdaterTest {
  static final List<String> seen = Collections.synchronizedList(new ArrayList<String>());
  static HttpServer serve(final int code, final String to) throws Exception {
    HttpServer s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
    s.createContext("/", new HttpHandler() { public void handle(HttpExchange x) throws java.io.IOException {
      seen.add(String.valueOf(x.getRequestHeaders().getFirst("Authorization")));
      if (to != null) x.getResponseHeaders().set("Location", to);
      x.sendResponseHeaders(code, -1); x.close();
    }});
    s.start(); return s;
  }
  static String at(HttpServer s) { return "http://127.0.0.1:" + s.getAddress().getPort() + "/"; }
  static void is(boolean ok, String what) { if (!ok) throw new AssertionError(what); System.out.println("ok  " + what); }

  public static void main(String[] a) throws Exception {
    is(Updater.newer("2.7", "2.6"), "2.7 is newer than 2.6");
    is(Updater.newer("2.10", "2.9"), "2.10 is newer than 2.9");
    is(Updater.newer("2.6.1", "2.6"), "2.6.1 is newer than 2.6");
    is(!Updater.newer("2.6", "2.6") && !Updater.newer("2.6.0", "2.6"), "the same version is not newer");
    is(!Updater.newer("2.5", "2.6") && !Updater.newer("nonsense", "2.6"), "older or odd versions are not newer");
    HttpServer files = serve(200, null), github = serve(302, at(files) + "f.apk"), expired = serve(401, null), sneaky = serve(302, "ftp://127.0.0.1/f.apk"), loop = serve(302, "/again");
    try {
      is(Updater.open(at(github), "K", "x").getResponseCode() == 200, "a download follows the redirect");
      is(seen.equals(Arrays.asList("Bearer K", "null")), "the key is not passed to the download host");
      try { Updater.open(at(expired), "K", "x"); is(false, "expired key"); } catch (Updater.Refused e) { is(Updater.why(e).contains("expired"), "an expired key is explained"); }
      try { Updater.open(at(sneaky), "K", "x"); is(false, "protocol change"); } catch (java.io.IOException e) { is(e.getMessage().startsWith("Insecure"), "a redirect to another protocol is refused"); }
      try { Updater.open(at(loop), "K", "x"); is(false, "loop"); } catch (java.io.IOException e) { is(e.getMessage().startsWith("Too many"), "endless redirects stop"); }
    } finally { for (HttpServer s : Arrays.asList(files, github, expired, sneaky, loop)) s.stop(0); }
  }
}
