"""Writes the small interface/exception sources of the Webcraft XML DOM stand-in."""
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
files = {
 'org/w3c/dom/Document.java': '''package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM Document. */
public interface Document extends Node {
    Element getDocumentElement();
    NodeList getElementsByTagName(String name);
    NodeList getElementsByTagNameNS(String namespaceURI, String localName);
}''',
 'org/w3c/dom/Attr.java': '''package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM Attr. */
public interface Attr extends Node {
    String getName();
    String getValue();
    Element getOwnerElement();
}''',
 'org/w3c/dom/CharacterData.java': '''package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM CharacterData. */
public interface CharacterData extends Node {
    String getData();
    int getLength();
}''',
 'org/w3c/dom/Text.java': '''package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM Text. */
public interface Text extends CharacterData {
    String getWholeText();
}''',
 'org/w3c/dom/CDATASection.java': '''package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM CDATASection. */
public interface CDATASection extends Text {
}''',
 'org/w3c/dom/Comment.java': '''package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM Comment. */
public interface Comment extends CharacterData {
}''',
 'org/w3c/dom/NodeList.java': '''package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM NodeList. */
public interface NodeList {
    Node item(int index);
    int getLength();
}''',
 'org/w3c/dom/NamedNodeMap.java': '''package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM NamedNodeMap. */
public interface NamedNodeMap {
    Node getNamedItem(String name);
    Node getNamedItemNS(String namespaceURI, String localName);
    Node item(int index);
    int getLength();
}''',
 'org/xml/sax/EntityResolver.java': '''package org.xml.sax;
/** Webcraft XML stand-in: SAX EntityResolver. */
public interface EntityResolver {
    InputSource resolveEntity(String publicId, String systemId) throws SAXException, java.io.IOException;
}''',
 'org/xml/sax/ErrorHandler.java': '''package org.xml.sax;
/** Webcraft XML stand-in: SAX ErrorHandler. */
public interface ErrorHandler {
    void warning(SAXParseException exception) throws SAXException;
    void error(SAXParseException exception) throws SAXException;
    void fatalError(SAXParseException exception) throws SAXException;
}''',
 'org/xml/sax/SAXException.java': '''package org.xml.sax;
/** Webcraft XML stand-in: SAXException. */
public class SAXException extends Exception {
    private final Exception exception;
    public SAXException() { super(); this.exception = null; }
    public SAXException(String message) { super(message); this.exception = null; }
    public SAXException(Exception e) { super(e == null ? null : e.toString()); this.exception = e; }
    public SAXException(String message, Exception e) { super(message); this.exception = e; }
    public Exception getException() { return exception; }
    @Override public Throwable getCause() { return exception; }
    @Override public String getMessage() { String m = super.getMessage(); return m == null && exception != null ? exception.getMessage() : m; }
}''',
 'org/xml/sax/SAXParseException.java': '''package org.xml.sax;
/** Webcraft XML stand-in: SAXParseException (line and column of the error). */
public class SAXParseException extends SAXException {
    private final int line, column;
    public SAXParseException(String message, int line, int column) { super(message); this.line = line; this.column = column; }
    public int getLineNumber() { return line; }
    public int getColumnNumber() { return column; }
    public String getPublicId() { return null; }
    public String getSystemId() { return null; }
    @Override public String toString() { return "org.xml.sax.SAXParseException; lineNumber: " + line + "; columnNumber: " + column + "; " + getMessage(); }
}''',
 'org/xml/sax/InputSource.java': '''package org.xml.sax;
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
}''',
 'javax/xml/parsers/ParserConfigurationException.java': '''package javax.xml.parsers;
/** Webcraft XML stand-in. */
public class ParserConfigurationException extends Exception {
    public ParserConfigurationException() { super(); }
    public ParserConfigurationException(String msg) { super(msg); }
}''',
 'javax/xml/parsers/DocumentBuilderFactory.java': '''package javax.xml.parsers;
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
}''',
 'javax/xml/parsers/DocumentBuilder.java': '''package javax.xml.parsers;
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
}''',
}
for rel, body in files.items():
    p = os.path.join(S, rel.replace('/', os.sep)); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(body + '\n')
print('wrote', len(files))
