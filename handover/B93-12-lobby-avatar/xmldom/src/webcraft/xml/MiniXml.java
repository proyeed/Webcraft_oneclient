package webcraft.xml;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.w3c.dom.*;
import org.xml.sax.SAXParseException;

/**
 * Webcraft XML stand-in: a small, pure-Java XML parser that builds a read-only W3C DOM. Webcraft's in-browser Java
 * runtime has no javax.xml, so PolyCompose's SVG icons (SvgDoc) and other mods' XML readers had nothing to parse with.
 * Handles elements, attributes, namespaces (xmlns / xmlns:p), text, CDATA, comments, processing instructions, the
 * XML declaration, a DOCTYPE (skipped; nothing outside the text is ever loaded) and the five named entities plus
 * numeric character references.
 */
public final class MiniXml {
    private MiniXml() {}

    public static final String XMLNS = "http://www.w3.org/2000/xmlns/";
    public static final String XML = "http://www.w3.org/XML/1998/namespace";

    public static Document parse(String s, boolean namespaceAware, boolean keepComments) throws SAXParseException {
        Doc d = new Doc();
        new P(s, d, keepComments).run();
        return d;
    }

    // ---------------------------------------------------------------- nodes
    public abstract static class N implements Node {
        Doc doc; N parent; final List<N> kids = new ArrayList<>(0);
        public Node getParentNode() { return parent; }
        public NodeList getChildNodes() { return new L(kids); }
        public Node getFirstChild() { return kids.isEmpty() ? null : kids.get(0); }
        public Node getLastChild() { return kids.isEmpty() ? null : kids.get(kids.size() - 1); }
        public Node getPreviousSibling() { if (parent == null) return null; int i = parent.kids.indexOf(this); return i > 0 ? parent.kids.get(i - 1) : null; }
        public Node getNextSibling() { if (parent == null) return null; int i = parent.kids.indexOf(this); return i >= 0 && i + 1 < parent.kids.size() ? parent.kids.get(i + 1) : null; }
        public NamedNodeMap getAttributes() { return null; }
        public Document getOwnerDocument() { return doc; }
        public String getNamespaceURI() { return null; }
        public String getPrefix() { return null; }
        public String getLocalName() { return null; }
        public boolean hasChildNodes() { return !kids.isEmpty(); }
        public boolean hasAttributes() { return false; }
        public String getNodeValue() { return null; }
        public String getTextContent() {
            StringBuilder b = new StringBuilder(); text(this, b); return b.toString();
        }
        static void text(N n, StringBuilder b) {
            for (N k : n.kids) {
                short t = k.getNodeType();
                if (t == TEXT_NODE || t == CDATA_SECTION_NODE) b.append(((T) k).data);
                else if (t == ELEMENT_NODE) text(k, b);
            }
        }
        public String lookupNamespaceURI(String prefix) {
            for (N n = this; n != null; n = n.parent) if (n instanceof E) { String u = ((E) n).declared(prefix); if (u != null) return u.isEmpty() ? null : u; }
            if ("xml".equals(prefix)) return XML;
            return null;
        }
        public String lookupPrefix(String uri) {
            if (uri == null) return null;
            for (N n = this; n != null; n = n.parent) if (n instanceof E) for (A a : ((E) n).attrs) {
                if (XMLNS.equals(a.ns) && uri.equals(a.value) && a.qname.startsWith("xmlns:")) return a.qname.substring(6);
            }
            return null;
        }
    }

    public static final class Doc extends N implements Document {
        E root;
        public Doc() { doc = this; }
        public String getNodeName() { return "#document"; }
        public short getNodeType() { return DOCUMENT_NODE; }
        public Element getDocumentElement() { return root; }
        public String getTextContent() { return null; }
        public NodeList getElementsByTagName(String name) { List<N> o = new ArrayList<>(); if (root != null) E.collect(root, name, null, false, o); return new L(o); }
        public NodeList getElementsByTagNameNS(String ns, String local) { List<N> o = new ArrayList<>(); if (root != null) E.collect(root, local, ns, true, o); return new L(o); }
    }

    public static final class E extends N implements Element {
        final String qname; String ns, local, prefix; final List<A> attrs = new ArrayList<>(2);
        E(String qname) { this.qname = qname; int c = qname.indexOf(':'); prefix = c > 0 ? qname.substring(0, c) : null; local = c > 0 ? qname.substring(c + 1) : qname; }
        public String getNodeName() { return qname; }
        public String getTagName() { return qname; }
        public short getNodeType() { return ELEMENT_NODE; }
        public String getNamespaceURI() { return ns; }
        public String getPrefix() { return prefix; }
        public String getLocalName() { return local; }
        public boolean hasAttributes() { return !attrs.isEmpty(); }
        public NamedNodeMap getAttributes() { return new AM(attrs); }
        String declared(String p) {
            String want = p == null || p.isEmpty() ? "xmlns" : "xmlns:" + p;
            for (A a : attrs) if (a.qname.equals(want)) return a.value;
            return null;
        }
        public String getAttribute(String name) { for (A a : attrs) if (a.qname.equals(name)) return a.value; return ""; }
        public boolean hasAttribute(String name) { for (A a : attrs) if (a.qname.equals(name)) return true; return false; }
        public Attr getAttributeNode(String name) { for (A a : attrs) if (a.qname.equals(name)) return a; return null; }
        public String getAttributeNS(String uri, String localName) {
            for (A a : attrs) if (eq(a.ns, uri) && a.local.equals(localName)) return a.value;
            return "";
        }
        public boolean hasAttributeNS(String uri, String localName) { for (A a : attrs) if (eq(a.ns, uri) && a.local.equals(localName)) return true; return false; }
        public NodeList getElementsByTagName(String name) { List<N> o = new ArrayList<>(); for (N k : kids) if (k instanceof E) collect((E) k, name, null, false, o); return new L(o); }
        public NodeList getElementsByTagNameNS(String uri, String localName) { List<N> o = new ArrayList<>(); for (N k : kids) if (k instanceof E) collect((E) k, localName, uri, true, o); return new L(o); }
        static void collect(E e, String name, String uri, boolean nsMode, List<N> out) {
            boolean hit = nsMode ? ("*".equals(name) || e.local.equals(name)) && ("*".equals(uri) || eq(e.ns, uri)) : "*".equals(name) || e.qname.equals(name);
            if (hit) out.add(e);
            for (N k : e.kids) if (k instanceof E) collect((E) k, name, uri, nsMode, out);
        }
        static boolean eq(String a, String b) { return a == null || a.isEmpty() ? b == null || b.isEmpty() : a.equals(b); }
    }

    public static final class A extends N implements Attr {
        final String qname; String ns, local, prefix; final String value; final E owner;
        A(E owner, String qname, String value) { this.owner = owner; this.qname = qname; this.value = value; int c = qname.indexOf(':'); prefix = c > 0 ? qname.substring(0, c) : null; local = c > 0 ? qname.substring(c + 1) : qname; }
        public String getNodeName() { return qname; }
        public String getName() { return qname; }
        public String getValue() { return value; }
        public String getNodeValue() { return value; }
        public String getTextContent() { return value; }
        public short getNodeType() { return ATTRIBUTE_NODE; }
        public Element getOwnerElement() { return owner; }
        public Node getParentNode() { return null; }
        public String getNamespaceURI() { return ns; }
        public String getPrefix() { return prefix; }
        public String getLocalName() { return local; }
    }

    public static class T extends N implements Text {
        final String data; final short type;
        T(String data, short type) { this.data = data; this.type = type; }
        public String getNodeName() { return type == CDATA_SECTION_NODE ? "#cdata-section" : "#text"; }
        public short getNodeType() { return type; }
        public String getNodeValue() { return data; }
        public String getData() { return data; }
        public int getLength() { return data.length(); }
        public String getTextContent() { return data; }
        public String getWholeText() { return data; }
    }

    public static final class C extends N implements Comment {
        final String data; C(String d) { data = d; }
        public String getNodeName() { return "#comment"; }
        public short getNodeType() { return COMMENT_NODE; }
        public String getNodeValue() { return data; }
        public String getData() { return data; }
        public int getLength() { return data.length(); }
        public String getTextContent() { return data; }
    }

    static final class L implements NodeList {
        final List<? extends Node> l; L(List<? extends Node> l) { this.l = l; }
        public Node item(int i) { return i >= 0 && i < l.size() ? l.get(i) : null; }
        public int getLength() { return l.size(); }
    }

    static final class AM implements NamedNodeMap {
        final List<A> l; AM(List<A> l) { this.l = l; }
        public Node getNamedItem(String n) { for (A a : l) if (a.qname.equals(n)) return a; return null; }
        public Node getNamedItemNS(String uri, String local) { for (A a : l) if (E.eq(a.ns, uri) && a.local.equals(local)) return a; return null; }
        public Node item(int i) { return i >= 0 && i < l.size() ? l.get(i) : null; }
        public int getLength() { return l.size(); }
    }

    // ---------------------------------------------------------------- parser
    static final class P {
        final String s; final Doc d; final boolean keepComments; int i;
        P(String s, Doc d, boolean keepComments) {
            if (s.startsWith("\uFEFF")) s = s.substring(1);
            // XML 1.0 section 2.11: CRLF and lone CR are read as LF.
            this.s = s.indexOf('\r') < 0 ? s : s.replace("\r\n", "\n").replace('\r', '\n');
            this.d = d; this.keepComments = keepComments;
        }

        SAXParseException err(String m) {
            int line = 1, col = 1; for (int k = 0; k < i && k < s.length(); k++) { if (s.charAt(k) == '\n') { line++; col = 1; } else col++; }
            return new SAXParseException(m, line, col);
        }

        void run() throws SAXParseException {
            N cur = d;
            List<E> stack = new ArrayList<>();
            StringBuilder text = new StringBuilder();
            while (i < s.length()) {
                char c = s.charAt(i);
                if (c != '<') { int j = s.indexOf('<', i); if (j < 0) j = s.length(); text.append(decode(s.substring(i, j))); i = j; continue; }
                flush(cur, text);
                if (s.startsWith("<!--", i)) { int j = s.indexOf("-->", i + 4); if (j < 0) throw err("unclosed comment"); if (keepComments && cur != d) add(cur, new C(s.substring(i + 4, j))); i = j + 3; }
                else if (s.startsWith("<![CDATA[", i)) { int j = s.indexOf("]]>", i + 9); if (j < 0) throw err("unclosed CDATA"); add(cur, new T(s.substring(i + 9, j), Node.CDATA_SECTION_NODE)); i = j + 3; }
                else if (s.startsWith("<?", i)) { int j = s.indexOf("?>", i + 2); if (j < 0) throw err("unclosed processing instruction"); i = j + 2; }
                else if (s.startsWith("<!", i)) { skipDecl(); }
                else if (s.startsWith("</", i)) {
                    int j = s.indexOf('>', i); if (j < 0) throw err("unclosed end tag");
                    String name = s.substring(i + 2, j).trim();
                    if (stack.isEmpty() || !stack.get(stack.size() - 1).qname.equals(name)) throw err("end tag </" + name + "> does not match");
                    stack.remove(stack.size() - 1); cur = stack.isEmpty() ? d : stack.get(stack.size() - 1); i = j + 1;
                } else {
                    i++;
                    String name = name();
                    E e = new E(name);
                    boolean empty = false;
                    while (true) {
                        ws();
                        if (i >= s.length()) throw err("unclosed start tag <" + name);
                        char k = s.charAt(i);
                        if (k == '/') { if (i + 1 < s.length() && s.charAt(i + 1) == '>') { empty = true; i += 2; break; } throw err("bad '/' in <" + name); }
                        if (k == '>') { i++; break; }
                        String an = name(); ws();
                        if (i >= s.length() || s.charAt(i) != '=') throw err("attribute " + an + " has no value");
                        i++; ws();
                        char q = i < s.length() ? s.charAt(i) : 0;
                        if (q != '"' && q != '\'') throw err("attribute " + an + " value is not quoted");
                        int j = s.indexOf(q, i + 1); if (j < 0) throw err("unclosed attribute value");
                        String v = decode(s.substring(i + 1, j)).replace('\t', ' ').replace('\n', ' ').replace('\r', ' ');
                        i = j + 1;
                        e.attrs.add(new A(e, an, v));
                    }
                    if (cur == d) { if (d.root != null) throw err("more than one root element"); d.root = e; e.parent = d; e.doc = d; d.kids.add(e); }
                    else add(cur, e);
                    resolve(e);
                    if (!empty) { stack.add(e); cur = e; }
                }
            }
            flush(cur, text);
            if (!stack.isEmpty()) throw err("unclosed element <" + stack.get(stack.size() - 1).qname + ">");
            if (d.root == null) throw err("no root element");
        }

        void resolve(E e) {
            for (A a : e.attrs) {
                if (a.qname.equals("xmlns") || a.qname.startsWith("xmlns:")) a.ns = XMLNS;
                else if (a.prefix != null) a.ns = a.prefix.equals("xml") ? XML : e.lookupNamespaceURI(a.prefix);
            }
            e.ns = e.lookupNamespaceURI(e.prefix);
        }

        void add(N parent, N k) { k.parent = parent; k.doc = d; parent.kids.add(k); }

        void flush(N cur, StringBuilder text) {
            if (text.length() == 0) return;
            if (cur != d) add(cur, new T(text.toString(), Node.TEXT_NODE));
            text.setLength(0);
        }

        void skipDecl() throws SAXParseException {
            // <!DOCTYPE ...> with an optional [internal subset]; nothing in it is fetched or applied.
            int depth = 0;
            for (int j = i + 2; j < s.length(); j++) {
                char c = s.charAt(j);
                if (c == '[') depth++;
                else if (c == ']') depth--;
                else if (c == '>' && depth <= 0) { i = j + 1; return; }
            }
            throw err("unclosed declaration");
        }

        void ws() { while (i < s.length() && Character.isWhitespace(s.charAt(i))) i++; }

        String name() throws SAXParseException {
            int st = i;
            while (i < s.length()) { char c = s.charAt(i); if (Character.isWhitespace(c) || c == '=' || c == '>' || c == '/' ) break; i++; }
            if (i == st) throw err("name expected");
            return s.substring(st, i);
        }

        String decode(String t) throws SAXParseException {
            int a = t.indexOf('&'); if (a < 0) return t;
            StringBuilder b = new StringBuilder(t.length());
            int k = 0;
            while (a >= 0) {
                b.append(t, k, a);
                int e = t.indexOf(';', a); if (e < 0) throw err("unterminated entity");
                String ent = t.substring(a + 1, e);
                switch (ent) {
                    case "lt": b.append('<'); break;
                    case "gt": b.append('>'); break;
                    case "amp": b.append('&'); break;
                    case "quot": b.append('"'); break;
                    case "apos": b.append('\''); break;
                    default:
                        if (ent.startsWith("#x") || ent.startsWith("#X")) b.appendCodePoint(Integer.parseInt(ent.substring(2), 16));
                        else if (ent.startsWith("#")) b.appendCodePoint(Integer.parseInt(ent.substring(1)));
                        else b.append('&').append(ent).append(';'); // undeclared entity: kept as written
                }
                k = e + 1; a = t.indexOf('&', k);
            }
            b.append(t, k, t.length());
            return b.toString();
        }
    }
}
