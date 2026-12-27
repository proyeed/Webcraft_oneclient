package webcraft.net;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * JVM test double for Webcraft's native webcraft/net/BrowserFetch (recipe 280), used only by
 * NET1Test on this PC to drive the ported CIOEngine end to end. Same contract as the JS native:
 * start() returns at once, state() is polled, headers come back as "name: value" lines.
 * Also records the last request's header lines so the test can print what would reach fetch().
 */
public final class BrowserFetch {
    static final HttpClient C = HttpClient.newBuilder().followRedirects(HttpClient.Redirect.NORMAL).build();
    static final Map<Integer, CompletableFuture<HttpResponse<byte[]>>> Q = new ConcurrentHashMap<>();
    static final AtomicInteger N = new AtomicInteger(1);
    public static volatile String lastHeaders, lastMethod, lastUrl;

    public static boolean canBlock() { return true; }

    public static int start(String method, String url, String headers, byte[] body) {
        lastHeaders = headers; lastMethod = method; lastUrl = url;
        HttpRequest.Builder b = HttpRequest.newBuilder(URI.create(url));
        for (String line : headers.split("\n")) {
            int c = line.indexOf(':');
            if (c <= 0) continue;
            String k = line.substring(0, c).trim();
            // the JDK, like the browser, refuses to let callers set these
            if (k.equalsIgnoreCase("Content-Length") || k.equalsIgnoreCase("Host") || k.equalsIgnoreCase("Connection")) continue;
            b.header(k, line.substring(c + 1).trim());
        }
        b.method(method, body == null ? HttpRequest.BodyPublishers.noBody() : HttpRequest.BodyPublishers.ofByteArray(body));
        int id = N.getAndIncrement();
        Q.put(id, C.sendAsync(b.build(), HttpResponse.BodyHandlers.ofByteArray()));
        return id;
    }

    public static int state(int id) {
        CompletableFuture<HttpResponse<byte[]>> f = Q.get(id);
        if (f == null) return -1;
        if (!f.isDone()) return 0;
        return f.isCompletedExceptionally() ? -1 : 1;
    }

    static HttpResponse<byte[]> r(int id) { return Q.get(id).join(); }
    public static int status(int id) { return r(id).statusCode(); }
    public static String statusText(int id) { return ""; }
    public static String headers(int id) {
        StringBuilder sb = new StringBuilder();
        r(id).headers().map().forEach((k, v) -> { for (String x : v) sb.append(k).append(": ").append(x).append('\n'); });
        return sb.toString();
    }
    public static byte[] body(int id) { return r(id).body(); }
    public static String error(int id) {
        try { Q.get(id).join(); return "none"; } catch (Exception e) { return String.valueOf(e.getCause()); }
    }
    public static void free(int id) {
        CompletableFuture<HttpResponse<byte[]>> f = Q.remove(id);
        if (f != null) f.cancel(true);
    }
}
