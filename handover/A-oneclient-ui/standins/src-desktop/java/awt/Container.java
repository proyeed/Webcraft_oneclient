package java.awt;

/** Webcraft stand-in (no desktop AWT in the browser JVM); holds no children. */
public class Container extends Component {
    public Container() {}
    public int getComponentCount() { return 0; }
    public Component[] getComponents() { return new Component[0]; }
    public Insets getInsets() { return null; }
}
