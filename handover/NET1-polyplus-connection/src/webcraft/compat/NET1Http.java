package webcraft.compat;

import java.io.IOException;
import java.util.List;
import java.util.Map;
import kotlin.coroutines.Continuation;
import kotlin.coroutines.CoroutineContext;
import org.polyfrost.polyplus.libs.coroutines.Job;
import org.polyfrost.polyplus.libs.ktor.client.engine.HttpClientEngine;
import org.polyfrost.polyplus.libs.ktor.client.engine.KtorCallContextElement;
import org.polyfrost.polyplus.libs.ktor.client.plugins.HttpRequestTimeoutException;
import org.polyfrost.polyplus.libs.ktor.client.plugins.HttpTimeoutCapability;
import org.polyfrost.polyplus.libs.ktor.client.plugins.HttpTimeoutConfig;
import org.polyfrost.polyplus.libs.ktor.client.request.ClientUpgradeContent;
import org.polyfrost.polyplus.libs.ktor.client.request.HttpRequestData;
import org.polyfrost.polyplus.libs.ktor.client.request.HttpResponseData;
import org.polyfrost.polyplus.libs.ktor.http.ContentType;
import org.polyfrost.polyplus.libs.ktor.http.Headers;
import org.polyfrost.polyplus.libs.ktor.http.HeadersBuilder;
import org.polyfrost.polyplus.libs.ktor.http.HttpProtocolVersion;
import org.polyfrost.polyplus.libs.ktor.http.HttpStatusCode;
import org.polyfrost.polyplus.libs.ktor.http.content.OutgoingContent;
import org.polyfrost.polyplus.libs.ktor.util.date.DateJvmKt;
import org.polyfrost.polyplus.libs.ktor.utils.io.ByteChannelCtorKt;
import webcraft.net.BrowserFetch;

/**
 * NET1: body of PolyPlus's Ktor CIOEngine.execute on Webcraft.
 *
 * On a PC, CIOEngine opens a java.nio SocketChannel and speaks HTTP/1.1 (and TLS) itself.
 * A browser page has no sockets: Webcraft's SelectorProvider.openSocketChannel() gives null,
 * so Ktor's tcpConnect threw NPE in checkNotNull and then NPE again in buildOrClose's
 * result.close() ("Cannot invoke java/io/Closeable.close()V on null").
 *
 * This sends the same request (URL, method, headers merged the way Ktor's mergeHeaders does,
 * body bytes) through the browser's own fetch() and hands Ktor a normal HttpResponseData, so
 * every Ktor plugin PolyPlus installs (ContentNegotiation, HttpTimeout, DefaultRequest, auth
 * headers) runs unchanged. NET1Port.java copies every static method of this class into
 * CIOEngine (owner renamed), so no new class has to ship in a jar.
 *
 * No lambdas or inner classes here: NET1Port copies methods only.
 */
public final class NET1Http {
    private NET1Http() {}

    /** Same value as Ktor's KTOR_DEFAULT_USER_AGENT (mergeHeaders adds it on the JVM). */
    private static final String KTOR_UA = "ktor-client";

    public static Object net1$execute(HttpClientEngine engine, HttpRequestData data, Continuation<?> cont) throws Throwable {
        String url = data.getUrl().toString();
        String method = data.getMethod().getValue();
        OutgoingContent body = data.getBody();

        if (body instanceof ClientUpgradeContent || body instanceof OutgoingContent.ProtocolUpgrade) {
            // WebSocket upgrade (PolyConnection: wss://plus.polyfrost.org/websocket).
            // The browser WebSocket API cannot send request headers, and the server refuses the
            // upgrade without "Authorization: Bearer <token>" (HTTP 401 "Authorization header was
            // missing", see HANDOVER.md). Fail with that reason; PolyConnection's own retry and
            // "Lost connection ... Reconnecting" path stays as the mod wrote it.
            throw new IOException("Webcraft: " + method + " " + url + " is a WebSocket upgrade; the browser WebSocket API"
                    + " cannot send the Authorization header this server requires (it answers 401 'Authorization header was missing')");
        }

        byte[] bytes = net1$bodyBytes(body, method, url);
        String headers = net1$mergeHeaders(data.getHeaders(), body);

        if (!BrowserFetch.canBlock()) {
            throw new IOException("Webcraft: " + method + " " + url
                    + " was started on the render thread; the browser can only wait for fetch() on a background thread");
        }

        long timeout = net1$requestTimeout(data);
        long deadline = timeout > 0 ? System.currentTimeMillis() + timeout : Long.MAX_VALUE;
        Job job = data.getExecutionContext();
        long requestTime = System.currentTimeMillis();

        int id = BrowserFetch.start(method, url, headers, bytes);
        try {
            int st;
            while ((st = BrowserFetch.state(id)) == 0) {
                if (!job.isActive()) throw job.getCancellationException();
                if (System.currentTimeMillis() > deadline) {
                    throw new HttpRequestTimeoutException(url, Long.valueOf(timeout), null);
                }
                Thread.sleep(4L); // a background fiber yields here, so the browser can deliver the response
            }
            if (st < 0) {
                throw new IOException("Webcraft: browser fetch() failed for " + method + " " + url + ": " + BrowserFetch.error(id)
                        + " (a browser reports a CORS refusal and a network error the same way)");
            }
            HeadersBuilder hb = new HeadersBuilder(8);
            net1$parseHeaders(BrowserFetch.headers(id), hb);
            byte[] resp = BrowserFetch.body(id);
            if (resp == null) resp = new byte[0];
            return new HttpResponseData(
                    HttpStatusCode.Companion.fromValue(BrowserFetch.status(id)),
                    DateJvmKt.GMTDate(Long.valueOf(requestTime)),
                    hb.build(),
                    HttpProtocolVersion.Companion.getHTTP_1_1(),
                    ByteChannelCtorKt.ByteReadChannel(resp, 0, resp.length),
                    net1$callContext(cont));
        } finally {
            BrowserFetch.free(id);
        }
    }

    /** Ktor engine callContext(): the call's own context (its Job is the CompletableJob Ktor completes), not the async() wrapper's. */
    static CoroutineContext net1$callContext(Continuation<?> cont) {
        KtorCallContextElement el = (KtorCallContextElement) cont.getContext().get(KtorCallContextElement.Companion);
        return el != null ? el.getCallContext() : cont.getContext();
    }

    static byte[] net1$bodyBytes(OutgoingContent body, String method, String url) throws IOException {
        if (body == null || body instanceof OutgoingContent.NoContent) return null;
        if (body instanceof OutgoingContent.ByteArrayContent) return ((OutgoingContent.ByteArrayContent) body).bytes();
        // shortcut: streamed bodies (ReadChannelContent / WriteChannelContent, e.g. multipart uploads) need a
        // suspending read of the channel before fetch(); upgrade when a PolyPlus upload path is exercised.
        throw new IOException("Webcraft: " + method + " " + url + " has a streamed request body ("
                + body.getClass().getName() + "); the NET1 fetch port sends byte-array bodies only");
    }

    /** Ktor 3 mergeHeaders(requestHeaders, content, block), JVM branch, written out without a lambda. */
    static String net1$mergeHeaders(Headers request, OutgoingContent content) {
        StringBuilder out = new StringBuilder();
        HeadersBuilder all = new HeadersBuilder(8);
        net1$appendAll(all, request);
        if (content != null) net1$appendAll(all, content.getHeaders());
        Headers merged = all.build();
        for (Map.Entry<String, List<String>> e : merged.entries()) {
            String key = e.getKey();
            if (key.equalsIgnoreCase("Content-Length") || key.equalsIgnoreCase("Content-Type")) continue;
            List<String> values = e.getValue();
            if (key.equalsIgnoreCase("Date") || key.equalsIgnoreCase("Expires") || key.equalsIgnoreCase("Last-Modified")
                    || key.equalsIgnoreCase("If-Modified-Since") || key.equalsIgnoreCase("If-Unmodified-Since")) {
                for (int i = 0; i < values.size(); i++) net1$line(out, key, values.get(i));
            } else {
                String sep = key.equalsIgnoreCase("Cookie") ? "; " : ",";
                StringBuilder j = new StringBuilder();
                for (int i = 0; i < values.size(); i++) { if (i > 0) j.append(sep); j.append(values.get(i)); }
                net1$line(out, key, j.toString());
            }
        }
        if (request.get("User-Agent") == null && (content == null || content.getHeaders().get("User-Agent") == null)) {
            net1$line(out, "User-Agent", KTOR_UA); // the browser replaces it with its own (forbidden header)
        }
        String type = null;
        if (content != null) {
            ContentType ct = content.getContentType();
            if (ct != null) type = ct.toString();
            if (type == null) type = content.getHeaders().get("Content-Type");
        }
        if (type == null) type = request.get("Content-Type");
        if (type != null) net1$line(out, "Content-Type", type);
        // Content-Length is set by the browser from the body (forbidden header), so it is not passed.
        return out.toString();
    }

    static void net1$appendAll(HeadersBuilder b, Headers h) {
        if (h == null) return;
        for (Map.Entry<String, List<String>> e : h.entries()) {
            List<String> v = e.getValue();
            for (int i = 0; i < v.size(); i++) b.append(e.getKey(), v.get(i));
        }
    }

    static void net1$line(StringBuilder out, String k, String v) {
        out.append(k).append(": ").append(v).append('\n');
    }

    static void net1$parseHeaders(String text, HeadersBuilder hb) {
        if (text == null) return;
        int pos = 0, n = text.length();
        while (pos < n) {
            int nl = text.indexOf('\n', pos);
            if (nl < 0) nl = n;
            String line = text.substring(pos, nl);
            pos = nl + 1;
            int c = line.indexOf(':');
            if (c <= 0) continue;
            String name = line.substring(0, c).trim();
            // fetch() already removed the transfer coding, so the body is the decoded bytes:
            // passing these on would make Ktor decode or length-check a second time.
            if (name.equalsIgnoreCase("Content-Encoding") || name.equalsIgnoreCase("Content-Length")
                    || name.equalsIgnoreCase("Transfer-Encoding")) continue;
            hb.append(name, line.substring(c + 1).trim());
        }
    }

    static long net1$requestTimeout(HttpRequestData data) {
        HttpTimeoutConfig cfg = (HttpTimeoutConfig) data.getCapabilityOrNull(HttpTimeoutCapability.INSTANCE);
        if (cfg == null) return 0L;
        Long t = cfg.getRequestTimeoutMillis();
        if (t == null || t.longValue() <= 0L || t.longValue() == Long.MAX_VALUE) return 0L;
        return t.longValue();
    }
}
