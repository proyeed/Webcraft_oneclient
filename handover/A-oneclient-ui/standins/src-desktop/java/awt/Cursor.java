package java.awt;

/** Webcraft stand-in (no desktop AWT in the browser JVM): predefined cursor types only (Compose's PointerIcon). */
public class Cursor implements java.io.Serializable {
    public static final int DEFAULT_CURSOR = 0, CROSSHAIR_CURSOR = 1, TEXT_CURSOR = 2, WAIT_CURSOR = 3, SW_RESIZE_CURSOR = 4,
            SE_RESIZE_CURSOR = 5, NW_RESIZE_CURSOR = 6, NE_RESIZE_CURSOR = 7, N_RESIZE_CURSOR = 8, S_RESIZE_CURSOR = 9,
            W_RESIZE_CURSOR = 10, E_RESIZE_CURSOR = 11, HAND_CURSOR = 12, MOVE_CURSOR = 13, CUSTOM_CURSOR = -1;
    private static final String[] NAMES = {"Default Cursor", "Crosshair Cursor", "Text Cursor", "Wait Cursor", "Southwest Resize Cursor",
            "Southeast Resize Cursor", "Northwest Resize Cursor", "Northeast Resize Cursor", "North Resize Cursor", "South Resize Cursor",
            "West Resize Cursor", "East Resize Cursor", "Hand Cursor", "Move Cursor"};
    private static final Cursor[] PREDEFINED = new Cursor[NAMES.length];

    int type;
    protected String name;

    public Cursor(int type) {
        if (type < 0 || type >= NAMES.length) throw new IllegalArgumentException("illegal cursor type");
        this.type = type;
        this.name = NAMES[type];
    }

    protected Cursor(String name) { this.type = CUSTOM_CURSOR; this.name = name; }

    public static Cursor getPredefinedCursor(int type) {
        if (type < 0 || type >= NAMES.length) throw new IllegalArgumentException("illegal cursor type");
        synchronized (PREDEFINED) {
            if (PREDEFINED[type] == null) PREDEFINED[type] = new Cursor(type);
            return PREDEFINED[type];
        }
    }

    public static Cursor getDefaultCursor() { return getPredefinedCursor(DEFAULT_CURSOR); }
    public int getType() { return type; }
    public String getName() { return name; }
    public String toString() { return getClass().getName() + "[" + name + "]"; }
}
