package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM NodeList. */
public interface NodeList {
    Node item(int index);
    int getLength();
}
