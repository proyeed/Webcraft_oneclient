package java.awt.event;

import java.awt.Component;

/**
 * Webcraft stand-in (no desktop AWT in the browser JVM). PolyCompose builds these from GLFW key callbacks
 * (screen/ComposeScreen, hud/HudKeys) and Compose reads id, key code, char, location and modifiers.
 * VK_* constants are compile-time constants in Compose's bytecode, so only the commonly read ones are declared.
 */
public class KeyEvent extends InputEvent {
    public static final int KEY_FIRST = 400, KEY_LAST = 402, KEY_TYPED = 400, KEY_PRESSED = 401, KEY_RELEASED = 402;
    public static final int VK_UNDEFINED = 0;
    public static final char CHAR_UNDEFINED = 0xFFFF;
    public static final int KEY_LOCATION_UNKNOWN = 0, KEY_LOCATION_STANDARD = 1, KEY_LOCATION_LEFT = 2, KEY_LOCATION_RIGHT = 3, KEY_LOCATION_NUMPAD = 4;
    public static final int VK_ENTER = '\n', VK_BACK_SPACE = '\b', VK_TAB = '\t', VK_CANCEL = 0x03, VK_CLEAR = 0x0C, VK_SHIFT = 0x10,
            VK_CONTROL = 0x11, VK_ALT = 0x12, VK_PAUSE = 0x13, VK_CAPS_LOCK = 0x14, VK_ESCAPE = 0x1B, VK_SPACE = 0x20, VK_PAGE_UP = 0x21,
            VK_PAGE_DOWN = 0x22, VK_END = 0x23, VK_HOME = 0x24, VK_LEFT = 0x25, VK_UP = 0x26, VK_RIGHT = 0x27, VK_DOWN = 0x28,
            VK_DELETE = 0x7F, VK_INSERT = 0x9B, VK_META = 0x9D, VK_A = 0x41, VK_C = 0x43, VK_V = 0x56, VK_X = 0x58, VK_Z = 0x5A, VK_Y = 0x59;

    int keyCode;
    char keyChar;
    int keyLocation;
    int extendedKeyCode;

    public KeyEvent(Component source, int id, long when, int modifiers, int keyCode, char keyChar, int keyLocation) {
        super(source, id, when, modifiers);
        if (id == KEY_TYPED) {
            if (keyChar == CHAR_UNDEFINED) throw new IllegalArgumentException("invalid keyChar");
            if (keyCode != VK_UNDEFINED) throw new IllegalArgumentException("invalid keyCode");
            if (keyLocation != KEY_LOCATION_UNKNOWN) throw new IllegalArgumentException("invalid keyLocation");
        }
        this.keyCode = keyCode;
        this.keyChar = keyChar;
        this.keyLocation = keyLocation;
        this.extendedKeyCode = keyCode;
    }

    public KeyEvent(Component source, int id, long when, int modifiers, int keyCode, char keyChar) {
        this(source, id, when, modifiers, keyCode, keyChar, id == KEY_TYPED ? KEY_LOCATION_UNKNOWN : KEY_LOCATION_STANDARD);
    }

    public int getKeyCode() { return keyCode; }
    public void setKeyCode(int keyCode) { this.keyCode = keyCode; }
    public char getKeyChar() { return keyChar; }
    public void setKeyChar(char keyChar) { this.keyChar = keyChar; }
    public int getKeyLocation() { return keyLocation; }
    public int getExtendedKeyCode() { return extendedKeyCode; }
    public boolean isActionKey() { return keyChar == CHAR_UNDEFINED && keyCode != VK_UNDEFINED; }

    public static int getExtendedKeyCodeForChar(int c) {
        if (c >= 'a' && c <= 'z') return c - 32;
        if (c >= 'A' && c <= 'Z' || c >= '0' && c <= '9') return c;
        return c == 0 ? VK_UNDEFINED : 0x01000000 + c;
    }

    public static String getKeyText(int keyCode) {
        if (keyCode >= 'A' && keyCode <= 'Z' || keyCode >= '0' && keyCode <= '9') return String.valueOf((char) keyCode);
        switch (keyCode) {
            case VK_ENTER: return "Enter";
            case VK_BACK_SPACE: return "Backspace";
            case VK_TAB: return "Tab";
            case VK_SHIFT: return "Shift";
            case VK_CONTROL: return "Ctrl";
            case VK_ALT: return "Alt";
            case VK_META: return "Meta";
            case VK_ESCAPE: return "Escape";
            case VK_SPACE: return "Space";
            case VK_LEFT: return "Left";
            case VK_UP: return "Up";
            case VK_RIGHT: return "Right";
            case VK_DOWN: return "Down";
            case VK_DELETE: return "Delete";
            case VK_HOME: return "Home";
            case VK_END: return "End";
            case VK_PAGE_UP: return "Page Up";
            case VK_PAGE_DOWN: return "Page Down";
            default:
                if (keyCode >= 0x70 && keyCode <= 0x7B) return "F" + (keyCode - 0x6F);
                return (keyCode & 0x01000000) != 0 ? String.valueOf((char) (keyCode ^ 0x01000000)) : "Unknown keyCode: 0x" + Integer.toHexString(keyCode);
        }
    }

    public static String getKeyModifiersText(int modifiers) { return getModifiersExText(toEx(modifiers)); }

    public String paramString() { return "keyCode=" + keyCode + ",keyChar=" + (int) keyChar + ",keyLocation=" + keyLocation; }
}
