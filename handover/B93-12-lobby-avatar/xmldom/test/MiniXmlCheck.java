import java.io.*;
import java.util.*;
import java.util.zip.*;

/** Parses every .svg/.xml in the given jars (nested jars too) with webcraft.xml.MiniXml and with the JDK's own parser,
 *  and compares the trees: element names, namespace, local name, every attribute (qualified name, value, namespace)
 *  and text content. Prints one line per difference and a summary. */
public class MiniXmlCheck {
    static int files, same, diff, bothFail, miniOnlyFail, jdkOnlyFail;
    public static void main(String[] a) throws Exception {
        for (String j : a) scan(new ZipInputStream(new FileInputStream(j)), new File(j).getName());
        System.out.println("files " + files + " same " + same + " diff " + diff + " bothFail " + bothFail + " miniOnlyFail " + miniOnlyFail + " jdkOnlyFail " + jdkOnlyFail);
    }
    static void scan(ZipInputStream z, String pre) throws Exception {
        ZipEntry e;
        while ((e = z.getNextEntry()) != null) {
            byte[] b = readAll(z);
            String n = e.getName().toLowerCase(Locale.ROOT);
            if (n.endsWith(".jar")) { scan(new ZipInputStream(new ByteArrayInputStream(b)), pre + "!" + e.getName()); continue; }
            if (!(n.endsWith(".svg") || n.endsWith(".xml"))) continue;
            files++;
            String text = new String(b, "UTF-8");
            org.w3c.dom.Document m = null, j = null; String mErr = null, jErr = null;
            try { m = webcraft.xml.MiniXml.parse(text, true, true); } catch (Throwable t) { mErr = String.valueOf(t); }
            try {
                javax.xml.parsers.DocumentBuilderFactory f = javax.xml.parsers.DocumentBuilderFactory.newInstance();
                f.setNamespaceAware(true); f.setValidating(false);
                f.setFeature("http://apache.org/xml/features/nonvalidating/load-external-dtd", false);
                javax.xml.parsers.DocumentBuilder db = f.newDocumentBuilder();
                db.setErrorHandler(null); db.setEntityResolver((p, s) -> new org.xml.sax.InputSource(new StringReader("")));
                j = db.parse(new org.xml.sax.InputSource(new StringReader(text)));
            } catch (Throwable t) { jErr = String.valueOf(t); }
            String where = pre + "!" + e.getName();
            if (m == null && j == null) { bothFail++; continue; }
            if (m == null) { miniOnlyFail++; System.out.println("MINI FAILS " + where + " : " + mErr); continue; }
            if (j == null) { jdkOnlyFail++; System.out.println("JDK FAILS (mini ok) " + where + " : " + jErr); continue; }
            String d = cmp(m.getDocumentElement(), j.getDocumentElement(), "/");
            if (d == null) same++; else { diff++; System.out.println("DIFF " + where + " : " + d); }
        }
    }
    static String nz(String s) { return s == null ? "" : s; }
    static String cmp(org.w3c.dom.Element m, org.w3c.dom.Element j, String path) {
        String p = path + m.getNodeName();
        if (!m.getNodeName().equals(j.getNodeName())) return p + " name " + m.getNodeName() + " vs " + j.getNodeName();
        if (!nz(m.getLocalName()).equals(nz(j.getLocalName()))) return p + " localName " + m.getLocalName() + " vs " + j.getLocalName();
        if (!nz(m.getNamespaceURI()).equals(nz(j.getNamespaceURI()))) return p + " ns " + m.getNamespaceURI() + " vs " + j.getNamespaceURI();
        org.w3c.dom.NamedNodeMap ma = m.getAttributes(), ja = j.getAttributes();
        if (ma.getLength() != ja.getLength()) return p + " attr count " + ma.getLength() + " vs " + ja.getLength();
        for (int i = 0; i < ma.getLength(); i++) {
            org.w3c.dom.Node x = ma.item(i);
            String jv = j.getAttribute(x.getNodeName());
            if (!jv.equals(x.getNodeValue())) return p + " @" + x.getNodeName() + " '" + x.getNodeValue() + "' vs '" + jv + "'";
            if (x.getLocalName() != null && !m.getAttributeNS(x.getNamespaceURI(), x.getLocalName()).equals(j.getAttributeNS(x.getNamespaceURI(), x.getLocalName())))
                return p + " @NS " + x.getNodeName();
        }
        List<org.w3c.dom.Element> mk = kids(m), jk = kids(j);
        if (mk.size() != jk.size()) return p + " child elements " + mk.size() + " vs " + jk.size();
        for (int i = 0; i < mk.size(); i++) { String d = cmp(mk.get(i), jk.get(i), p + "/"); if (d != null) return d; }
        if (mk.isEmpty() && !m.getTextContent().equals(j.getTextContent())) return p + " text '" + m.getTextContent() + "' vs '" + j.getTextContent() + "'";
        return null;
    }
    static List<org.w3c.dom.Element> kids(org.w3c.dom.Element e) {
        List<org.w3c.dom.Element> o = new ArrayList<>();
        for (org.w3c.dom.Node n = e.getFirstChild(); n != null; n = n.getNextSibling()) if (n instanceof org.w3c.dom.Element) o.add((org.w3c.dom.Element) n);
        return o;
    }
    static byte[] readAll(InputStream in) throws IOException { ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[8192]; int n; while ((n = in.read(b)) > 0) o.write(b, 0, n); return o.toByteArray(); }
}
