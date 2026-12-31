import com.google.gson.*;
import com.google.gson.stream.JsonReader;
import java.io.*;
import java.nio.file.*;
import java.util.*;

/** OPT1 reference, run on the engine's own Gson classes (engine-classes bytecode).
 *  mode "ref": print, per case, desktop new Gson().toJson(el), el.toString(), and the primitive getAsString/isString.
 *  mode "load FILE": read an options.txt the way Options.load does (Splitter on ':' limit 2; "" -> "\"\""; JsonParser)
 *  and print each key's parsed element or the parse error kind, so a save/load round trip can be checked. */
public class GsonRef {
  static String q(String s) { return new Gson().toJson(new JsonPrimitive(s)); }
  public static void main(String[] a) throws Exception {
    if (a[0].equals("ref")) {
      List<JsonElement> cs = new ArrayList<>();
      cs.add(new JsonPrimitive(true)); cs.add(new JsonPrimitive(false));
      cs.add(new JsonPrimitive(70)); cs.add(new JsonPrimitive(0.5)); cs.add(new JsonPrimitive(1.0)); cs.add(new JsonPrimitive(0.5f));
      cs.add(new JsonPrimitive(1.0E-5)); cs.add(new JsonPrimitive(1.0E10)); cs.add(new JsonPrimitive(-1)); cs.add(new JsonPrimitive(120L));
      cs.add(new JsonPrimitive("fancy")); cs.add(new JsonPrimitive("opengl")); cs.add(new JsonPrimitive("en_us"));
      cs.add(new JsonPrimitive("a<b>&c='d'")); cs.add(new JsonPrimitive("quote\"back\\slash\ttab\nnl"));
      cs.add(new JsonPrimitive("uni \u00e9\u4e2d \u2028\u2029 \u0001")); cs.add(new JsonPrimitive(""));
      JsonArray ar = new JsonArray(); ar.add("vanilla"); ar.add("file/__mcweb_mod_x.zip"); ar.add(3); cs.add(ar);
      JsonObject ob = new JsonObject(); ob.addProperty("k", "v=1"); ob.addProperty("n", 2.5); ob.add("arr", ar.deepCopy()); cs.add(ob);
      StringBuilder sb = new StringBuilder("[");
      for (int i = 0; i < cs.size(); i++) {
        JsonElement e = cs.get(i);
        String gs = e.isJsonPrimitive() ? e.getAsString() : null;
        boolean isStr = e.isJsonPrimitive() && e.getAsJsonPrimitive().isString();
        if (i > 0) sb.append(",\n");
        sb.append("{\"toJson\":").append(q(new Gson().toJson(e))).append(",\"toString\":").append(q(e.toString()))
          .append(",\"prim\":").append(e.isJsonPrimitive()).append(",\"getAsString\":").append(gs == null ? "null" : q(gs))
          .append(",\"isString\":").append(isStr).append("}");
      }
      System.out.println(sb.append("]"));
    } else {
      for (String line : Files.readAllLines(Paths.get(a[1]))) {
        int c = line.indexOf(':'); if (c < 0) { System.out.println("SKIP " + line); continue; }
        String k = line.substring(0, c), v = line.substring(c + 1);
        JsonElement el = JsonParser.parseReader(new JsonReader(new StringReader(v.isEmpty() ? "\"\"" : v)));
        String kind = el.isJsonPrimitive() ? (el.getAsJsonPrimitive().isBoolean() ? "bool" : el.getAsJsonPrimitive().isNumber() ? "num" : (el.getAsString().isEmpty() ? "EMPTY" : "str")) : el.isJsonArray() ? "array" : "other";
        System.out.println(k + "\t" + kind + "\t" + new Gson().toJson(el));
      }
    }
  }
}
