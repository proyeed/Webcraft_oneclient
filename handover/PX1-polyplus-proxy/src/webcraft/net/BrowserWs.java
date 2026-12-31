package webcraft.net;

/**
 * Compile-time stub only. In Webcraft this class is native (recipe 720, jvm:js_translator.js), backed by the
 * browser's WebSocket to JJ's PX1 proxy (/fwd/ws). It is never shipped in a jar.
 * Byte contract: recv() gives server WebSocket frames (unmasked, as a server sends them), send() takes the
 * client's masked frames exactly as Ktor's RawWebSocketCommon writes them.
 */
public final class BrowserWs {
    private BrowserWs() {}
    public static boolean canBlock() { throw new UnsupportedOperationException(); }
    /** headerText: "Name: value\n" lines. Returns a handle; state() 0 = opening, 1 = open, -1 = failed/closed. */
    public static int open(String url, String headerText) { throw new UnsupportedOperationException(); }
    public static int state(int id) { throw new UnsupportedOperationException(); }
    /** Upstream handshake status: 101, the upstream's refusal (401, ...), or 0 when no upstream answer exists. */
    public static int status(int id) { throw new UnsupportedOperationException(); }
    public static String error(int id) { throw new UnsupportedOperationException(); }
    /** The upstream's refusal body (UTF-8), for a non-101 status. */
    public static byte[] message(int id) { throw new UnsupportedOperationException(); }
    public static void attach(int id, Object input, Object output) { throw new UnsupportedOperationException(); }
    public static int takePump() { throw new UnsupportedOperationException(); }
    public static Object input(int id) { throw new UnsupportedOperationException(); }
    public static Object output(int id) { throw new UnsupportedOperationException(); }
    public static byte[] recv(int id) { throw new UnsupportedOperationException(); }
    public static void send(int id, byte[] clientFrames) { throw new UnsupportedOperationException(); }
    /** True once the browser socket closed and every inbound byte (including the close frame) was taken. */
    public static boolean inboundDone(int id) { throw new UnsupportedOperationException(); }
    public static void close(int id) { throw new UnsupportedOperationException(); }
    public static void free(int id) { throw new UnsupportedOperationException(); }
}
