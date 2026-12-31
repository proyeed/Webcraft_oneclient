// FB1: Textifier text of named methods (and lambdas the list names) from a class file, without line numbers/frames.
// usage: java Dump <class file> <method name+desc>... ; prints "### name+desc" then the body. "*" = every method name list.
import java.io.*;
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.util.*;

public class Dump {
	public static void main(String[] args) throws Exception {
		ClassNode node = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(args[0]))).accept(node, ClassReader.SKIP_FRAMES);
		Set<String> want = new LinkedHashSet<>(Arrays.asList(args).subList(1, args.length));
		for (MethodNode m : node.methods) {
			String key = m.name + m.desc;
			if (want.contains("*")) { System.out.println(key + " " + m.instructions.size()); continue; }
			if (!want.contains(key) && !want.contains(m.name)) continue;
			Textifier t = new Textifier();
			TraceMethodVisitor v = new TraceMethodVisitor(t);
			m.accept(v);
			StringWriter w = new StringWriter();
			t.print(new PrintWriter(w));
			System.out.println("### " + key);
			for (String line : w.toString().split("\n")) {
				if (line.trim().startsWith("LINENUMBER") || line.trim().startsWith("MAXSTACK") || line.trim().startsWith("MAXLOCALS")) continue;
				System.out.println(line);
			}
		}
	}
}
