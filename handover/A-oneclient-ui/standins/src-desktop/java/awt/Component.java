package java.awt;

import java.util.Locale;

/**
 * Webcraft stand-in (no desktop AWT in the browser JVM). PolyCompose's screen/DummyComponent extends it so
 * Compose has an event source; nothing is ever shown. Only state that Compose reads is kept: bounds, focus,
 * locale, orientation, background. Listener methods accept and ignore listeners (no AWT event queue).
 */
public abstract class Component implements java.io.Serializable {
    int x, y, width, height;
    boolean focused, visible = true, enabled = true, focusable = true;
    Locale locale;
    Color background, foreground;
    ComponentOrientation orientation = ComponentOrientation.UNKNOWN;
    Cursor cursor;
    String name;

    protected Component() {}

    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public Container getParent() { return null; }
    public Toolkit getToolkit() { return Toolkit.getDefaultToolkit(); }
    public GraphicsConfiguration getGraphicsConfiguration() { return null; }
    public boolean isShowing() { return false; }
    public boolean isDisplayable() { return false; }
    public boolean isVisible() { return visible; }
    public void setVisible(boolean b) { visible = b; }
    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean b) { enabled = b; }
    public boolean isFocusable() { return focusable; }
    public void setFocusable(boolean b) { focusable = b; }
    public boolean hasFocus() { return focused; }
    public boolean isFocusOwner() { return focused; }
    public void requestFocus() { focused = true; }
    public boolean requestFocus(boolean temporary) { focused = true; return true; }
    public void requestFocus(java.awt.event.FocusEvent.Cause cause) { focused = true; }
    public boolean requestFocusInWindow() { focused = true; return true; }
    public boolean requestFocusInWindow(java.awt.event.FocusEvent.Cause cause) { focused = true; return true; }
    public void transferFocus() { focused = false; }
    public Locale getLocale() { return locale != null ? locale : Locale.getDefault(); }
    public void setLocale(Locale l) { locale = l; }
    public ComponentOrientation getComponentOrientation() { return orientation; }
    public void setComponentOrientation(ComponentOrientation o) { orientation = o; }
    public Color getBackground() { return background; }
    public void setBackground(Color c) { background = c; }
    public Color getForeground() { return foreground; }
    public void setForeground(Color c) { foreground = c; }
    public Cursor getCursor() { return cursor != null ? cursor : Cursor.getDefaultCursor(); }
    public void setCursor(Cursor c) { cursor = c; }
    public int getX() { return x; }
    public int getY() { return y; }
    public int getWidth() { return width; }
    public int getHeight() { return height; }
    public Point getLocation() { return new Point(x, y); }
    public Point getLocationOnScreen() { return new Point(x, y); }
    public Dimension getSize() { return new Dimension(width, height); }
    public void setSize(int w, int h) { width = w; height = h; }
    public void setSize(Dimension d) { setSize(d.width, d.height); }
    public void setLocation(int x, int y) { this.x = x; this.y = y; }
    public void setBounds(int x, int y, int w, int h) { this.x = x; this.y = y; width = w; height = h; }
    public Rectangle getBounds() { return new Rectangle(x, y, width, height); }
    public Dimension getPreferredSize() { return getSize(); }
    public Dimension getMinimumSize() { return new Dimension(0, 0); }
    public Dimension getMaximumSize() { return new Dimension(Short.MAX_VALUE, Short.MAX_VALUE); }
    public void paint(Graphics g) {}
    public void repaint() {}
    public void revalidate() {}
    public void invalidate() {}
    public void validate() {}
    public void dispatchEvent(AWTEvent e) {}
    public java.awt.event.FocusListener[] getFocusListeners() { return new java.awt.event.FocusListener[0]; }
    public void addFocusListener(java.awt.event.FocusListener l) {}
    public void removeFocusListener(java.awt.event.FocusListener l) {}
    public void addKeyListener(java.awt.event.KeyListener l) {}
    public void removeKeyListener(java.awt.event.KeyListener l) {}
    public void addMouseListener(java.awt.event.MouseListener l) {}
    public void removeMouseListener(java.awt.event.MouseListener l) {}
    public void addMouseMotionListener(java.awt.event.MouseMotionListener l) {}
    public void removeMouseMotionListener(java.awt.event.MouseMotionListener l) {}
    public void addMouseWheelListener(java.awt.event.MouseWheelListener l) {}
    public void removeMouseWheelListener(java.awt.event.MouseWheelListener l) {}
    public void addComponentListener(java.awt.event.ComponentListener l) {}
    public void removeComponentListener(java.awt.event.ComponentListener l) {}
    public void addInputMethodListener(java.awt.event.InputMethodListener l) {}
    public void removeInputMethodListener(java.awt.event.InputMethodListener l) {}
    public java.awt.im.InputMethodRequests getInputMethodRequests() { return null; }
    public java.awt.im.InputContext getInputContext() { return null; }
    public void enableInputMethods(boolean enable) {}
    public String toString() { return getClass().getName() + "[" + x + "," + y + "," + width + "x" + height + "]"; }
}
