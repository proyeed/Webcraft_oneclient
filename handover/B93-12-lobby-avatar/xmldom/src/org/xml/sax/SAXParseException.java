package org.xml.sax;
/** Webcraft XML stand-in: SAXParseException (line and column of the error). */
public class SAXParseException extends SAXException {
    private final int line, column;
    public SAXParseException(String message, int line, int column) { super(message); this.line = line; this.column = column; }
    public int getLineNumber() { return line; }
    public int getColumnNumber() { return column; }
    public String getPublicId() { return null; }
    public String getSystemId() { return null; }
    @Override public String toString() { return "org.xml.sax.SAXParseException; lineNumber: " + line + "; columnNumber: " + column + "; " + getMessage(); }
}
