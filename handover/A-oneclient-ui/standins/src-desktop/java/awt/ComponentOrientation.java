package java.awt;

import java.util.Locale;

/** Webcraft stand-in (no desktop AWT in the browser JVM). */
public final class ComponentOrientation implements java.io.Serializable {
    private static final int HORIZ = 2, LTR = 4;
    public static final ComponentOrientation LEFT_TO_RIGHT = new ComponentOrientation(HORIZ | LTR);
    public static final ComponentOrientation RIGHT_TO_LEFT = new ComponentOrientation(HORIZ);
    public static final ComponentOrientation UNKNOWN = new ComponentOrientation(HORIZ | LTR);
    private final int bits;

    private ComponentOrientation(int bits) { this.bits = bits; }

    public boolean isHorizontal() { return (bits & HORIZ) != 0; }
    public boolean isLeftToRight() { return (bits & LTR) != 0; }

    public static ComponentOrientation getOrientation(Locale locale) {
        String lang = locale == null ? "" : locale.getLanguage();
        return "iw".equals(lang) || "he".equals(lang) || "ar".equals(lang) || "fa".equals(lang) || "ur".equals(lang) ? RIGHT_TO_LEFT : LEFT_TO_RIGHT;
    }
}
