package javax.xml.parsers;
/** Webcraft XML stand-in: a DocumentBuilderFactory whose builders use webcraft.xml.MiniXml (pure Java, no DTD fetch). */
public class DocumentBuilderFactory {
    boolean namespaceAware, validating, ignoringComments, coalescing, expandEntityReferences = true, xinclude;
    protected DocumentBuilderFactory() {}
    public static DocumentBuilderFactory newInstance() { return new DocumentBuilderFactory(); }
    public static DocumentBuilderFactory newDefaultInstance() { return new DocumentBuilderFactory(); }
    public static DocumentBuilderFactory newNSInstance() { DocumentBuilderFactory f = new DocumentBuilderFactory(); f.namespaceAware = true; return f; }
    public static DocumentBuilderFactory newInstance(String className, ClassLoader loader) { return new DocumentBuilderFactory(); }
    public DocumentBuilder newDocumentBuilder() throws ParserConfigurationException { return new DocumentBuilder(this); }
    public void setNamespaceAware(boolean v) { namespaceAware = v; }
    public boolean isNamespaceAware() { return namespaceAware; }
    public void setValidating(boolean v) { validating = v; }
    public boolean isValidating() { return validating; }
    public void setIgnoringComments(boolean v) { ignoringComments = v; }
    public boolean isIgnoringComments() { return ignoringComments; }
    public void setIgnoringElementContentWhitespace(boolean v) {}
    public void setCoalescing(boolean v) { coalescing = v; }
    public boolean isCoalescing() { return coalescing; }
    public void setExpandEntityReferences(boolean v) { expandEntityReferences = v; }
    public boolean isExpandEntityReferences() { return expandEntityReferences; }
    public void setXIncludeAware(boolean v) { xinclude = v; }
    public boolean isXIncludeAware() { return xinclude; }
    /** Security features (disallow-doctype-decl, external entities, secure processing) are what this parser does anyway: it never loads anything outside the text it is given. */
    public void setFeature(String name, boolean value) throws ParserConfigurationException {}
    public boolean getFeature(String name) throws ParserConfigurationException { return false; }
    public void setAttribute(String name, Object value) {}
    public Object getAttribute(String name) { return null; }
}
