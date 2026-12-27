package org.w3c.dom;
/** Webcraft XML stand-in: W3C DOM Attr. */
public interface Attr extends Node {
    String getName();
    String getValue();
    Element getOwnerElement();
}
