// static check: ASM BasicVerifier data-flow analysis of every method (stack/local types, no class loading)
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;
import java.nio.file.*;

public class Verify {
    public static void main(String[] a) throws Exception {
        for (String f : a) {
            ClassNode cn = new ClassNode();
            new ClassReader(Files.readAllBytes(Paths.get(f))).accept(cn, 0);
            int bad = 0;
            for (MethodNode mn : cn.methods) {
                try { new Analyzer<>(new BasicVerifier()).analyze(cn.name, mn); }
                catch (AnalyzerException e) { bad++; System.out.println("  " + mn.name + mn.desc + ": " + e.getMessage()); }
            }
            System.out.println((bad == 0 ? "OK   " : "FAIL ") + f + " (" + cn.methods.size() + " methods)");
        }
    }
}
