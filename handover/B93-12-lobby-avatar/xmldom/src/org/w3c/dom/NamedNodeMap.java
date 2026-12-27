package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM NamedNodeMap. */
public interface NamedNodeMap {
    Node getNamedItem(String name);
    Node getNamedItemNS(String namespaceURI, String localName);
    Node item(int index);
    int getLength();
}
