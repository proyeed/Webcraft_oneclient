package java.awt;

import java.util.EventObject;

/** Webcraft stand-in (no desktop AWT in the browser JVM): event id and consumed flag, as in the JDK. */
public abstract class AWTEvent extends EventObject {
    protected int id;
    protected boolean consumed;

    public AWTEvent(Object source, int id) {
        super(source);
        this.id = id;
    }

    public int getID() { return id; }
    public void setSource(Object newSource) { source = newSource; }
    protected void consume() { consumed = true; }
    protected boolean isConsumed() { return consumed; }
    public String paramString() { return ""; }
    public String toString() { return getClass().getName() + "[id=" + id + "," + paramString() + "]"; }
}
