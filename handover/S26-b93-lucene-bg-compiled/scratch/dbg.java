import java.nio.file.*;
public class dbg { public static void main(String[] a) throws Exception { String l = Files.readAllLines(Path.of("scratch/docs.txt")).get(0); System.out.println(l.length() + " [" + l + "]"); System.out.println(S26Probe.dbg2(l)); } }
