package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM Document. */
public interface Document extends Node {
    Element getDocumentElement();
    NodeList getElementsByTagName(String name);
    NodeList getElementsByTagNameNS(String namespaceURI, String localName);
}
