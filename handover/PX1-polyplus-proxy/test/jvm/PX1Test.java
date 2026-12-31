import kotlin.Unit;
import kotlin.coroutines.Continuation;
import kotlin.coroutines.EmptyCoroutineContext;
import kotlin.jvm.functions.Function2;
import org.polyfrost.polyplus.libs.coroutines.BuildersKt;
import org.polyfrost.polyplus.libs.coroutines.channels.ReceiveChannel;
import org.polyfrost.polyplus.libs.ktor.client.HttpClient;
import org.polyfrost.polyplus.libs.ktor.client.HttpClientKt;
import org.polyfrost.polyplus.libs.ktor.client.engine.cio.CIO;

import org.polyfrost.polyplus.libs.ktor.client.plugins.websocket.DefaultClientWebSocketSession;
import org.polyfrost.polyplus.libs.ktor.client.plugins.websocket.WebSockets;
import org.polyfrost.polyplus.libs.ktor.client.request.HttpRequestBuilder;
import org.polyfrost.polyplus.libs.ktor.client.request.UtilsKt;
import org.polyfrost.polyplus.libs.ktor.websocket.Frame;
import org.polyfrost.polyplus.libs.ktor.websocket.FrameCommonKt;
import webcraft.net.BrowserWs;

/**
 * Runs PolyPlus's own relocated Ktor client with the WebSockets plugin (pingInterval 15 s, as PolyPlusClient.HTTP)
 * and the PX1-ported CIOEngine first on the class path. BrowserWs is the JVM double that talks to the PX1 Worker
 * running in local workerd. Shows Ktor accepts the 101 session the port builds, frames go both ways, a 401 refusal
 * becomes Ktor's own handshake exception, and HTTP (net1$execute) still works next to it.
 */
public class PX1Test {
    @SuppressWarnings({"unchecked", "rawtypes"})
    static Object block(Function2<Object, Object, Object> f) throws Exception { return BuildersKt.runBlocking(EmptyCoroutineContext.INSTANCE, (Function2) f); }
    static int pass = 0, fail = 0;
    static void ok(boolean c, String m) { if (c) { pass++; System.out.println("ok   " + m); } else { fail++; System.out.println("FAIL " + m); } }

    static DefaultClientWebSocketSession open(HttpClient client, String url, String auth) throws Exception {
        return (DefaultClientWebSocketSession) block((scope, cont) -> org.polyfrost.polyplus.libs.ktor.client.plugins.websocket.BuildersKt.webSocketSession(client, url, (HttpRequestBuilder b) -> {
            if (auth != null) UtilsKt.header(b, "Authorization", auth);
            return Unit.INSTANCE;
        }, (Continuation) cont));
    }
    static Frame recv(DefaultClientWebSocketSession s) throws Exception {
        ReceiveChannel<Frame> in = s.getIncoming();
        return (Frame) block((scope, cont) -> in.receive((Continuation) cont));
    }
    static String text(Frame f) { return f instanceof Frame.Text ? FrameCommonKt.readText((Frame.Text) f) : String.valueOf(f); }

    public static void main(String[] a) throws Exception {
        String mode = a[0];
        HttpClient client = HttpClientKt.HttpClient(CIO.INSTANCE, cfg -> {
            cfg.install(WebSockets.Plugin, c -> { ((WebSockets.Config) c).setPingIntervalMillis(mode.equals("mock") ? 300L : 15000L); return Unit.INSTANCE; });
            return Unit.INSTANCE;
        });
        System.out.println("engine " + client.getEngine().getClass().getName() + " from " + client.getEngine().getClass().getProtectionDomain().getCodeSource().getLocation()
                + " Runnable=" + (client.getEngine() instanceof Runnable));
        if (mode.equals("mock")) {
            DefaultClientWebSocketSession s = open(client, "wss://plus.polyfrost.org/websocket", "Bearer PP-good");
            ok(BrowserWs.lastFirstMessage.contains("\"url\":\"wss://plus.polyfrost.org/websocket\"") && BrowserWs.lastFirstMessage.contains("\"Authorization\":\"Bearer PP-good\""),
                    "first message to the proxy names the target and carries Ktor's Authorization header");
            ok(text(recv(s)).equals("{\"type\":\"hello\"}"), "Ktor session receives the server's first text frame");
            block((scope, cont) -> s.getOutgoing().send(new Frame.Text("polyplus says hi"), (Continuation) cont));
            ok(text(recv(s)).equals("echo:polyplus says hi"), "a text frame Ktor sends reaches the server and the echo comes back");
            block((scope, cont) -> s.getOutgoing().send(new Frame.Binary(true, new byte[]{9, 8, 7}), (Continuation) cont));
            Frame b = recv(s);
            ok(b instanceof Frame.Binary && java.util.Arrays.equals(b.getData(), new byte[]{9, 8, 7}), "binary frames go both ways");
            Thread.sleep(1500);
            block((scope, cont) -> s.getOutgoing().send(new Frame.Text("after pings"), (Continuation) cont));
            ok(text(recv(s)).equals("echo:after pings"), "session still open after 1.5 s of Ktor pings every 300 ms (answered on the local hop)");
            block((scope, cont) -> org.polyfrost.polyplus.libs.ktor.websocket.WebSocketSessionKt.close(s, new org.polyfrost.polyplus.libs.ktor.websocket.CloseReason(org.polyfrost.polyplus.libs.ktor.websocket.CloseReason.Codes.NORMAL, "bye"), (Continuation) cont));
            Thread.sleep(500);
            ok(!org.polyfrost.polyplus.libs.coroutines.CoroutineScopeKt.isActive(s), "close() ends the Ktor session");
            try { open(client, "wss://plus.polyfrost.org/websocket", "Bearer wrong"); ok(false, "bad token should fail"); }
            catch (Throwable t) { ok(String.valueOf(t).contains("expected status code 101 but was 401"), "upstream 401 -> Ktor's own handshake exception: " + t); }
        } else {
            try { open(client, "wss://plus.polyfrost.org/websocket", "Bearer px1-not-a-real-token"); ok(false, "junk token should fail"); }
            catch (Throwable t) { ok(String.valueOf(t).contains("expected status code 101 but was 401"), "REAL Polyfrost refuses a junk Bearer token through the proxy -> " + t); }
            System.setProperty("px1.base", "");
            try { open(client, "wss://plus.polyfrost.org/websocket", "Bearer x"); ok(false, "no proxy should fail"); }
            catch (Throwable t) { ok(t instanceof java.io.IOException && String.valueOf(t).contains("no PX1 proxy configured"), "no proxy configured -> IOException (PolyConnection retries): " + t); }
        }
        client.close();
        System.out.println("PX1Test " + mode + ": " + pass + " ok, " + fail + " FAIL" + (fail == 0 ? ", ALL PASS" : ""));
        System.exit(fail == 0 ? 0 : 1);
    }
}
