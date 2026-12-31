package java.awt;

/**
 * Webcraft stand-in (no desktop AWT in the browser JVM). Extends the first probe shim
 * (C:\Users\JJ\Documents\Codex\2026-12-08\con\work\awt-shim) with what Compose reads at runtime.
 * There is no AWT system clipboard: PolyCompose's own platform/HostClipboard (GLFW) is used instead.
 */
public abstract class Toolkit {
    private static Toolkit instance;

    protected Toolkit() {}

    public static synchronized Toolkit getDefaultToolkit() {
        if (instance == null) instance = new Toolkit() {};
        return instance;
    }

    public int getScreenResolution() { return 96; }
    public void beep() {}
    public void sync() {}
    /** Caps/Num/Scroll lock state is not visible to the page: report "off", as headless AWT cannot either. */
    public boolean getLockingKeyState(int keyCode) { return false; }
    public int getMenuShortcutKeyMask() { return java.awt.event.InputEvent.CTRL_MASK; }
    public int getMenuShortcutKeyMaskEx() { return java.awt.event.InputEvent.CTRL_DOWN_MASK; }
    public Dimension getScreenSize() { return new Dimension(1920, 1080); }
    public static boolean isHeadless() { return false; }
}
