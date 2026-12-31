package java.awt.event;

import java.awt.AWTEvent;
import java.awt.Component;

/** Webcraft stand-in (no desktop AWT in the browser JVM). */
public class ComponentEvent extends AWTEvent {
    public static final int COMPONENT_MOVED = 100, COMPONENT_RESIZED = 101, COMPONENT_SHOWN = 102, COMPONENT_HIDDEN = 103;

    public ComponentEvent(Component source, int id) { super(source, id); }

    public Component getComponent() { return source instanceof Component c ? c : null; }
}
