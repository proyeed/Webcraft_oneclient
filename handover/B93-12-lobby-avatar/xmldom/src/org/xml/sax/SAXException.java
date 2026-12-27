package org.xml.sax;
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
}
