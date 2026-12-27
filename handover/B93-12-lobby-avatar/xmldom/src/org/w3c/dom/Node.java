package org.w3c.dom;

/** Webcraft XML stand-in: the part of the W3C DOM Node interface that mods in the pack call (see xmlrefs.txt). */
public interface Node {
    short ELEMENT_NODE = 1;
    short ATTRIBUTE_NODE = 2;
    short TEXT_NODE = 3;
    short CDATA_SECTION_NODE = 4;
    short PROCESSING_INSTRUCTION_NODE = 7;
    short COMMENT_NODE = 8;
    short DOCUMENT_NODE = 9;

    String getNodeName();
    String getNodeValue();
    short getNodeType();
    Node getParentNode();
    NodeList getChildNodes();
    Node getFirstChild();
    Node getLastChild();
    Node getPreviousSibling();
    Node getNextSibling();
    NamedNodeMap getAttributes();
    Document getOwnerDocument();
    String getNamespaceURI();
    String getPrefix();
    String getLocalName();
    boolean hasChildNodes();
    boolean hasAttributes();
    String getTextContent();
    String lookupPrefix(String namespaceURI);
    String lookupNamespaceURI(String prefix);
}
