package java.awt.event;

import java.awt.Component;

/** Webcraft stand-in (no desktop AWT in the browser JVM): modifier masks and accessors as in the JDK. */
public abstract class InputEvent extends ComponentEvent {
    public static final int SHIFT_MASK = 1, CTRL_MASK = 2, META_MASK = 4, ALT_MASK = 8, ALT_GRAPH_MASK = 32;
    public static final int BUTTON1_MASK = 16, BUTTON2_MASK = 8, BUTTON3_MASK = 4;
    public static final int SHIFT_DOWN_MASK = 64, CTRL_DOWN_MASK = 128, META_DOWN_MASK = 256, ALT_DOWN_MASK = 512;
    public static final int BUTTON1_DOWN_MASK = 1024, BUTTON2_DOWN_MASK = 2048, BUTTON3_DOWN_MASK = 4096, ALT_GRAPH_DOWN_MASK = 8192;

    long when;
    int modifiers;

    InputEvent(Component source, int id, long when, int modifiers) {
        super(source, id);
        this.when = when;
        this.modifiers = toEx(modifiers);
    }

    /** Old-style masks (bits below 64) are turned into the extended ones, as the JDK constructors do. */
    static int toEx(int m) {
        int ex = m & ~63;
        if ((m & SHIFT_MASK) != 0) ex |= SHIFT_DOWN_MASK;
        if ((m & CTRL_MASK) != 0) ex |= CTRL_DOWN_MASK;
        if ((m & META_MASK) != 0) ex |= META_DOWN_MASK;
        if ((m & ALT_MASK) != 0) ex |= ALT_DOWN_MASK;
        if ((m & ALT_GRAPH_MASK) != 0) ex |= ALT_GRAPH_DOWN_MASK;
        return ex;
    }

    public static int getMaskForButton(int button) {
        if (button < 1 || button > 20) throw new IllegalArgumentException("button doesn't exist " + button);
        return button <= 3 ? 1024 << (button - 1) : 1 << (button + 10);
    }

    public boolean isShiftDown() { return (modifiers & SHIFT_DOWN_MASK) != 0; }
    public boolean isControlDown() { return (modifiers & CTRL_DOWN_MASK) != 0; }
    public boolean isMetaDown() { return (modifiers & META_DOWN_MASK) != 0; }
    public boolean isAltDown() { return (modifiers & ALT_DOWN_MASK) != 0; }
    public boolean isAltGraphDown() { return (modifiers & ALT_GRAPH_DOWN_MASK) != 0; }
    public long getWhen() { return when; }
    public int getModifiers() {
        int m = 0;
        if (isShiftDown()) m |= SHIFT_MASK;
        if (isControlDown()) m |= CTRL_MASK;
        if (isMetaDown()) m |= META_MASK;
        if (isAltDown()) m |= ALT_MASK;
        if (isAltGraphDown()) m |= ALT_GRAPH_MASK;
        return m;
    }
    public int getModifiersEx() { return modifiers; }
    public void consume() { consumed = true; }
    public boolean isConsumed() { return consumed; }
    public static String getModifiersExText(int modifiers) {
        StringBuilder b = new StringBuilder();
        if ((modifiers & META_DOWN_MASK) != 0) b.append("Meta+");
        if ((modifiers & CTRL_DOWN_MASK) != 0) b.append("Ctrl+");
        if ((modifiers & ALT_DOWN_MASK) != 0) b.append("Alt+");
        if ((modifiers & SHIFT_DOWN_MASK) != 0) b.append("Shift+");
        if ((modifiers & ALT_GRAPH_DOWN_MASK) != 0) b.append("Alt Graph+");
        return b.length() > 0 ? b.substring(0, b.length() - 1) : "";
    }
}
