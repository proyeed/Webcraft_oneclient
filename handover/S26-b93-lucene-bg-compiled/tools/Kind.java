import java.io.*;
public class Kind { public static void main(String[] a) throws Exception {
  BufferedReader r = new BufferedReader(new InputStreamReader(System.in)); String l;
  while ((l = r.readLine()) != null) { l = l.trim(); if (l.isEmpty()) continue;
    try { Class<?> c = Class.forName(l.replace('/', '.'), false, ClassLoader.getPlatformClassLoader());
      System.out.println(l + " " + (c.isInterface() ? "I" : "C") + " " + (java.lang.reflect.Modifier.isFinal(c.getModifiers()) ? "F" : "-"));
    } catch (Throwable t) { System.out.println(l + " ? -"); } } } }
