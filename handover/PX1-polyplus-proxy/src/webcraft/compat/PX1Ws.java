package webcraft.compat;

import java.io.IOException;
import kotlin.coroutines.Continuation;
import kotlin.coroutines.CoroutineContext;
import kotlinx.io.Source;
import kotlinx.io.SourcesKt;
import org.polyfrost.polyplus.libs.ktor.client.engine.HttpClientEngine;
import org.polyfrost.polyplus.libs.ktor.client.request.ClientUpgradeContent;
import org.polyfrost.polyplus.libs.ktor.client.request.HttpRequestData;
import org.polyfrost.polyplus.libs.ktor.client.request.HttpResponseData;
import org.polyfrost.polyplus.libs.ktor.http.HeadersBuilder;
import org.polyfrost.polyplus.libs.ktor.http.HttpProtocolVersion;
import org.polyfrost.polyplus.libs.ktor.http.HttpStatusCode;
import org.polyfrost.polyplus.libs.ktor.http.content.OutgoingContent;
import org.polyfrost.polyplus.libs.ktor.util.date.DateJvmKt;
import org.polyfrost.polyplus.libs.ktor.utils.io.ByteChannel;
import org.polyfrost.polyplus.libs.ktor.utils.io.ByteChannelCtorKt;
import org.polyfrost.polyplus.libs.ktor.websocket.RawWebSocketCommon;
import webcraft.net.BrowserWs;

/**
 * PX1: WebSocket upgrades for PolyPlus's Ktor CIOEngine on Webcraft (supersedes NET1's "cannot send the
 * Authorization header" refusal; NET1's HTTP path net1$execute is kept byte for byte).
 *
 * On a PC, CIO opens a TCP+TLS socket, sends the HTTP upgrade with every request header (Authorization: Bearer
 * <PolyPlus token>), and on "101" wraps the socket's byte channels in RawWebSocketCommon (masking = true).
 * Here the same request goes to JJ's PX1 proxy through the browser's WebSocket API (native webcraft/net/BrowserWs,
 * recipe 720): the page sends the target URL and the request headers in its first message, the proxy opens the
 * upstream WebSocket with them. The upstream's answer is handed to Ktor as CIO would hand it over:
 *  - 101: HttpResponseData(101, body = RawWebSocketCommon over two ByteChannels). One pump thread moves the bytes:
 *    server frames (built by BrowserWs from the browser's messages) into the input channel, Ktor's masked client
 *    frames from the output channel to BrowserWs, which sends their payloads.
 *  - any other status: HttpResponseData(status, body bytes), so Ktor's WebSockets plugin raises its own
 *    "Handshake exception, expected status code 101 but was 401" and PolyConnection's 401 path runs unchanged.
 *  - no proxy / proxy unreachable: IOException (PolyConnection treats it as a transient failure and retries).
 * The pump thread runs CIOEngine.run() (PX1Port adds Runnable to CIOEngine) so no new class ships. No lambdas.
 */
public final class PX1Ws {
    private PX1Ws() {}

    public static Object px1$execute(HttpClientEngine engine, HttpRequestData data, Continuation<?> cont) throws Throwable {
        OutgoingContent body = data.getBody();
        if (!(body instanceof ClientUpgradeContent) && !(body instanceof OutgoingContent.ProtocolUpgrade)) {
            return NET1Http.net1$execute(engine, data, cont);
        }
        String url = data.getUrl().toString();
        String headers = NET1Http.net1$mergeHeaders(data.getHeaders(), body);
        if (!BrowserWs.canBlock()) {
            throw new IOException("Webcraft: WebSocket " + url + " was started on the render thread; the browser can only wait on a background thread");
        }
        long requestTime = System.currentTimeMillis();
        long deadline = requestTime + 20000L;
        int id = BrowserWs.open(url, headers);
        int st;
        while ((st = BrowserWs.state(id)) == 0) {
            if (!data.getExecutionContext().isActive()) { BrowserWs.close(id); throw data.getExecutionContext().getCancellationException(); }
            if (System.currentTimeMillis() > deadline) { BrowserWs.close(id); throw new IOException("Webcraft: WebSocket handshake through the PX1 proxy timed out for " + url); }
            Thread.sleep(4L);
        }
        CoroutineContext callContext = NET1Http.net1$callContext(cont);
        int status = BrowserWs.status(id);
        if (st < 0 && status <= 0) {
            String err = BrowserWs.error(id);
            BrowserWs.free(id);
            throw new IOException("Webcraft: WebSocket " + url + " could not be opened: " + err);
        }
        if (status != 101) {
            byte[] msg = BrowserWs.message(id);
            BrowserWs.free(id);
            if (msg == null) msg = new byte[0];
            HeadersBuilder hb = new HeadersBuilder(2);
            hb.append("Content-Type", "text/plain; charset=utf-8");
            return new HttpResponseData(HttpStatusCode.Companion.fromValue(status), DateJvmKt.GMTDate(Long.valueOf(requestTime)), hb.build(),
                    HttpProtocolVersion.Companion.getHTTP_1_1(), ByteChannelCtorKt.ByteReadChannel(msg, 0, msg.length), callContext);
        }
        ByteChannel input = new ByteChannel(false);
        ByteChannel output = new ByteChannel(false);
        RawWebSocketCommon session = new RawWebSocketCommon(input, output, 2147483647L, true, callContext, org.polyfrost.polyplus.libs.ktor.websocket.WebSocketChannelsConfig.Companion.getUNLIMITED());
        BrowserWs.attach(id, input, output);
        Thread pump = new Thread((Runnable) engine, "PX1-websocket-" + id);
        pump.setDaemon(true);
        pump.start();
        HeadersBuilder hb = new HeadersBuilder(2);
        hb.append("Upgrade", "websocket");
        hb.append("Connection", "Upgrade");
        return new HttpResponseData(HttpStatusCode.Companion.getSwitchingProtocols(), DateJvmKt.GMTDate(Long.valueOf(requestTime)), hb.build(),
                HttpProtocolVersion.Companion.getHTTP_1_1(), session, callContext);
    }

    /** CIOEngine.run(): the pump of the oldest WebSocket that has none yet. */
    public static void px1$pump() {
        int id = BrowserWs.takePump();
        if (id <= 0) return;
        ByteChannel input = (ByteChannel) BrowserWs.input(id);
        ByteChannel output = (ByteChannel) BrowserWs.output(id);
        try {
            while (true) {
                boolean moved = false;
                byte[] in = BrowserWs.recv(id);
                if (in != null && in.length > 0) {
                    input.getWriteBuffer().write(in, 0, in.length);
                    input.flushWriteBuffer();
                    moved = true;
                }
                if (!output.isClosedForRead()) {
                    Source src = output.getReadBuffer();
                    if (!src.exhausted()) {
                        byte[] out = SourcesKt.readByteArray(src);
                        BrowserWs.send(id, out);
                        moved = true;
                    }
                }
                if (BrowserWs.inboundDone(id)) { input.close(); break; }
                if (output.isClosedForRead() && BrowserWs.state(id) < 0) { input.close(); break; }
                if (!moved) Thread.sleep(20L);
            }
        } catch (Throwable t) {
            BrowserWs.close(id);
            input.cancel(t);
        } finally {
            BrowserWs.free(id);
        }
    }
}

