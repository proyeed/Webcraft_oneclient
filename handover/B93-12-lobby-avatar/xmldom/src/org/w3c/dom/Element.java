package org.w3c.dom;

/** Webcraft XML stand-in: W3C DOM Element (read-only part used by the pack). */
public interface Element extends Node {
    String getTagName();
    String getAttribute(String name);
    String getAttributeNS(String namespaceURI, String localName);
    boolean hasAttribute(String name);
    boolean hasAttributeNS(String namespaceURI, String localName);
    Attr getAttributeNode(String name);
    NodeList getElementsByTagName(String name);
    NodeList getElementsByTagNameNS(String namespaceURI, String localName);
}
