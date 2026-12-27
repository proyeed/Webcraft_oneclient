package javax.xml.parsers;
/** Webcraft XML stand-in: DocumentBuilder over webcraft.xml.MiniXml. */
public class DocumentBuilder {
    private final boolean ns, comments;
    private org.xml.sax.ErrorHandler errorHandler;
    DocumentBuilder(DocumentBuilderFactory f) { ns = f.namespaceAware; comments = !f.ignoringComments; }
    protected DocumentBuilder() { ns = false; comments = true; }
    public void setEntityResolver(org.xml.sax.EntityResolver r) {}
    public void setErrorHandler(org.xml.sax.ErrorHandler h) { errorHandler = h; }
    public boolean isNamespaceAware() { return ns; }
    public boolean isValidating() { return false; }
    public void reset() {}
    public org.w3c.dom.Document newDocument() { return new webcraft.xml.MiniXml.Doc(); }
    public org.w3c.dom.Document parse(org.xml.sax.InputSource in) throws org.xml.sax.SAXException, java.io.IOException {
        String text;
        if (in.getCharacterStream() != null) text = read(in.getCharacterStream());
        else if (in.getByteStream() != null) text = new String(bytes(in.getByteStream()), java.nio.charset.StandardCharsets.UTF_8);
        else throw new java.io.IOException("Webcraft XML: InputSource has no reader or stream");
        return run(text);
    }
    public org.w3c.dom.Document parse(java.io.InputStream in) throws org.xml.sax.SAXException, java.io.IOException {
        return run(new String(bytes(in), java.nio.charset.StandardCharsets.UTF_8));
    }
    public org.w3c.dom.Document parse(java.io.InputStream in, String systemId) throws org.xml.sax.SAXException, java.io.IOException { return parse(in); }
    public org.w3c.dom.Document parse(java.io.File f) throws org.xml.sax.SAXException, java.io.IOException {
        try (java.io.InputStream in = new java.io.FileInputStream(f)) { return parse(in); }
    }
    private org.w3c.dom.Document run(String text) throws org.xml.sax.SAXException {
        try { return webcraft.xml.MiniXml.parse(text, ns, comments); }
        catch (org.xml.sax.SAXParseException e) { if (errorHandler != null) errorHandler.fatalError(e); throw e; }
    }
    private static byte[] bytes(java.io.InputStream in) throws java.io.IOException {
        java.io.ByteArrayOutputStream o = new java.io.ByteArrayOutputStream(); byte[] buf = new byte[8192]; int n;
        while ((n = in.read(buf)) > 0) o.write(buf, 0, n);
        return o.toByteArray();
    }
    private static String read(java.io.Reader r) throws java.io.IOException {
        StringBuilder b = new StringBuilder(); char[] buf = new char[4096]; int n;
        while ((n = r.read(buf)) > 0) b.append(buf, 0, n);
        return b.toString();
    }
}
