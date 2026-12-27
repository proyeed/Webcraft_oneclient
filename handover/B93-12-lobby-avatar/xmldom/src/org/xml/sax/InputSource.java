package org.xml.sax;
/** Webcraft XML stand-in: SAX InputSource. */
public class InputSource {
    private java.io.Reader reader; private java.io.InputStream stream; private String systemId, publicId, encoding;
    public InputSource() {}
    public InputSource(String systemId) { this.systemId = systemId; }
    public InputSource(java.io.Reader reader) { this.reader = reader; }
    public InputSource(java.io.InputStream stream) { this.stream = stream; }
    public java.io.Reader getCharacterStream() { return reader; }
    public void setCharacterStream(java.io.Reader r) { reader = r; }
    public java.io.InputStream getByteStream() { return stream; }
    public void setByteStream(java.io.InputStream s) { stream = s; }
    public String getSystemId() { return systemId; }
    public void setSystemId(String s) { systemId = s; }
    public String getPublicId() { return publicId; }
    public void setPublicId(String s) { publicId = s; }
    public String getEncoding() { return encoding; }
    public void setEncoding(String e) { encoding = e; }
}
