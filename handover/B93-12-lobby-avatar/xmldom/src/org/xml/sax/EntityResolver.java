package org.xml.sax;
/** Webcraft XML stand-in: SAX EntityResolver. */
public interface EntityResolver {
    InputSource resolveEntity(String publicId, String systemId) throws SAXException, java.io.IOException;
}
