package webcraft.net;

import java.io.ByteArrayOutputStream;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.WebSocket;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.Map;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * JVM test double of the native BrowserWs (recipe 720): a java.net.http WebSocket to the PX1 proxy running in
 * local workerd stands in for the browser's WebSocket. Same contract as the JS native: first message
 * {url, headers}, control reply {open,status,message}, then recv() gives server frames and send() takes Ktor's
 * masked client frames (text/binary sent on, ping answered with a pong locally, close passed on).
 * Proxy base: system property px1.base (e.g. ws://127.0.0.1:8791), key px1.key; empty base = no proxy configured.
 */
public final class BrowserWs {
    private BrowserWs() {}
    static final class Rec {
        volatile int state, status; volatile String error = ""; volatile byte[] message;
        WebSocket ws; final ByteArrayOutputStream inbound = new ByteArrayOutputStream(); volatile boolean closed;
        Object input, output; final ByteArrayOutputStream pending = new ByteArrayOutputStream();
        final StringBuilder text = new StringBuilder(); final ByteArrayOutputStream bin = new ByteArrayOutputStream();
        int fragOp = 0;
    }
    static final Map<Integer, Rec> RECS = new ConcurrentHashMap<>();
    static final ArrayDeque<Integer> PUMPS = new ArrayDeque<>();
    static int next = 1;
    public static volatile String lastFirstMessage;

    public static boolean canBlock() { return true; }

    static String jsonEsc(String s) { return s.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n"); }

    public static synchronized int open(String url, String headerText) {
        int id = next++;
        Rec r = new Rec(); RECS.put(id, r);
        String base = System.getProperty("px1.base", "");
        if (base.isEmpty()) { r.state = -1; r.error = "no PX1 proxy configured (webcraft.px1.proxy); the browser WebSocket API cannot send the Authorization header"; return id; }
        StringBuilder h = new StringBuilder("{");
        for (String line : headerText.split("\n")) {
            int c = line.indexOf(':'); if (c <= 0) continue;
            if (h.length() > 1) h.append(',');
            h.append('"').append(jsonEsc(line.substring(0, c).trim())).append("\":\"").append(jsonEsc(line.substring(c + 1).trim())).append('"');
        }
        h.append('}');
        String first = "{\"url\":\"" + jsonEsc(url) + "\",\"headers\":" + h + "}";
        lastFirstMessage = first;
        WebSocket.Listener l = new WebSocket.Listener() {
            public void onOpen(WebSocket ws) { ws.sendText(first, true); ws.request(1); }
            public CompletionStage<?> onText(WebSocket ws, CharSequence data, boolean last) {
                if (r.state == 0) {
                    String s = data.toString();
                    Matcher st = Pattern.compile("\"status\":(\\d+)").matcher(s);
                    r.status = st.find() ? Integer.parseInt(st.group(1)) : 0;
                    if (s.contains("\"open\":true")) r.state = 1;
                    else { Matcher m = Pattern.compile("\"message\":\"((?:[^\"\\\\]|\\\\.)*)\"").matcher(s); r.message = (m.find() ? m.group(1) : "").getBytes(StandardCharsets.UTF_8); r.error = "proxy refused: HTTP " + r.status; r.state = -1; }
                } else synchronized (r) { frame(r.inbound, last ? 1 : 1, data.toString().getBytes(StandardCharsets.UTF_8)); }
                ws.request(1); return null;
            }
            public CompletionStage<?> onBinary(WebSocket ws, ByteBuffer data, boolean last) {
                byte[] b = new byte[data.remaining()]; data.get(b);
                synchronized (r) { frame(r.inbound, 2, b); }
                ws.request(1); return null;
            }
            public CompletionStage<?> onClose(WebSocket ws, int code, String reason) {
                byte[] rb = reason.getBytes(StandardCharsets.UTF_8), p = new byte[2 + rb.length];
                p[0] = (byte) (code >> 8); p[1] = (byte) code; System.arraycopy(rb, 0, p, 2, rb.length);
                synchronized (r) { frame(r.inbound, 8, p); r.closed = true; }
                if (r.state == 0) { r.state = -1; r.error = "proxy socket closed"; }
                return null;
            }
            public void onError(WebSocket ws, Throwable e) { synchronized (r) { r.closed = true; } if (r.state == 0) { r.state = -1; r.error = String.valueOf(e); } else r.state = -1; }
        };
        String key = System.getProperty("px1.key", "");
        HttpClient.newHttpClient().newWebSocketBuilder().subprotocols("msa1-fwd-v1")
                .buildAsync(URI.create(base + "/fwd/ws?token=" + key), l)
                .whenComplete((ws, e) -> { if (e != null) { r.state = -1; r.error = String.valueOf(e); } else r.ws = ws; });
        return id;
    }
    /** Server frame as a server sends it: FIN, opcode, unmasked length + payload. */
    static void frame(ByteArrayOutputStream o, int op, byte[] p) {
        o.write(0x80 | op);
        if (p.length < 126) o.write(p.length);
        else if (p.length < 65536) { o.write(126); o.write(p.length >> 8); o.write(p.length); }
        else { o.write(127); for (int i = 7; i >= 0; i--) o.write(i >= 4 ? 0 : (int) ((long) p.length >> (8 * i))); }
        o.write(p, 0, p.length);
    }
    public static int state(int id) { Rec r = RECS.get(id); return r == null ? -1 : r.state; }
    public static int status(int id) { Rec r = RECS.get(id); return r == null ? 0 : r.status; }
    public static String error(int id) { Rec r = RECS.get(id); return r == null ? "no such socket" : r.error; }
    public static byte[] message(int id) { Rec r = RECS.get(id); return r == null ? null : r.message; }
    public static synchronized void attach(int id, Object in, Object out) { Rec r = RECS.get(id); r.input = in; r.output = out; PUMPS.add(id); }
    public static synchronized int takePump() { Integer i = PUMPS.poll(); return i == null ? 0 : i; }
    public static Object input(int id) { return RECS.get(id).input; }
    public static Object output(int id) { return RECS.get(id).output; }
    public static byte[] recv(int id) { Rec r = RECS.get(id); if (r == null) return null; synchronized (r) { if (r.inbound.size() == 0) return null; byte[] b = r.inbound.toByteArray(); r.inbound.reset(); return b; } }
    public static boolean inboundDone(int id) { Rec r = RECS.get(id); if (r == null) return true; synchronized (r) { return r.closed && r.inbound.size() == 0; } }
    /** Parses Ktor's masked client frames; sends data frames, answers ping locally, passes close on. */
    public static void send(int id, byte[] bytes) {
        Rec r = RECS.get(id); if (r == null) return;
        r.pending.write(bytes, 0, bytes.length);
        byte[] b = r.pending.toByteArray(); int pos = 0;
        while (true) {
            if (b.length - pos < 2) break;
            int b0 = b[pos] & 255, b1 = b[pos + 1] & 255, op = b0 & 15; boolean fin = (b0 & 128) != 0, masked = (b1 & 128) != 0;
            long len = b1 & 127; int hp = pos + 2;
            if (len == 126) { if (b.length - hp < 2) break; len = ((b[hp] & 255) << 8) | (b[hp + 1] & 255); hp += 2; }
            else if (len == 127) { if (b.length - hp < 8) break; len = 0; for (int i = 0; i < 8; i++) len = (len << 8) | (b[hp + i] & 255); hp += 8; }
            int mk = hp; if (masked) hp += 4;
            if (b.length - hp < len) break;
            byte[] p = new byte[(int) len];
            for (int i = 0; i < len; i++) p[i] = (byte) (b[hp + i] ^ (masked ? b[mk + (i & 3)] : 0));
            pos = hp + (int) len;
            if (op == 9) { synchronized (r) { frame(r.inbound, 10, p); } continue; }
            if (op == 10) continue;
            if (op == 8) { int code = p.length >= 2 ? ((p[0] & 255) << 8) | (p[1] & 255) : 1000; String why = p.length > 2 ? new String(p, 2, p.length - 2, StandardCharsets.UTF_8) : ""; if (r.ws != null) r.ws.sendClose(code, why); continue; }
            int kind = op == 0 ? r.fragOp : op;
            if (op != 0) r.fragOp = op;
            if (kind == 1) { r.text.append(new String(p, StandardCharsets.UTF_8)); if (fin) { r.ws.sendText(r.text.toString(), true).join(); r.text.setLength(0); } }
            else if (kind == 2) { r.bin.write(p, 0, p.length); if (fin) { r.ws.sendBinary(ByteBuffer.wrap(r.bin.toByteArray()), true).join(); r.bin.reset(); } }
        }
        r.pending.reset(); r.pending.write(b, pos, b.length - pos);
    }
    public static void close(int id) { Rec r = RECS.get(id); if (r != null && r.ws != null) try { r.ws.sendClose(1000, ""); } catch (Throwable t) {} }
    public static void free(int id) { RECS.remove(id); }
}
