package webcraft.net;

/**
 * Compile-time stub only. At run time Webcraft's translator provides this class natively
 * (recipe 280-NET1-browser-fetch.json), backed by the browser's own fetch().
 * This file is never packed into any jar.
 */
public final class BrowserFetch {
    private BrowserFetch() {}
    /** 1 when the caller runs on a background fiber that may block (Thread.sleep yields to the browser). */
    public static native boolean canBlock();
    /** Starts fetch(url, {method, headers, body}); headers are "Name: value" lines. Returns a request id. */
    public static native int start(String method, String url, String headers, byte[] body);
    /** 0 = pending, 1 = response complete, -1 = failed (see error). */
    public static native int state(int id);
    public static native int status(int id);
    public static native String statusText(int id);
    /** Response headers as "name: value" lines (names lower-case, as the browser gives them). */
    public static native String headers(int id);
    public static native byte[] body(int id);
    public static native String error(int id);
    /** Aborts the request if still pending and forgets it. */
    public static native void free(int id);
}
