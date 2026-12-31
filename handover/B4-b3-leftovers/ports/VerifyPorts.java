import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;

/** Task B4: data-flow check (ASM BasicVerifier: stack shapes and local types, no class loading) of every *-port.class
 *  named on the command line. Prints FAIL lines; exit code 1 if any fails. Usage: VerifyPorts <class file>... */
public class VerifyPorts {
    public static void main(String[] args) throws Exception {
        int bad = 0;
        for (String a : args) {
            ClassNode cn = new ClassNode();
            new ClassReader(Files.readAllBytes(Path.of(a))).accept(cn, 0);
            for (MethodNode m : cn.methods) {
                if ((m.access & (Opcodes.ACC_ABSTRACT | Opcodes.ACC_NATIVE)) != 0) continue;
                try {
                    new Analyzer<>(new BasicVerifier()).analyze(cn.name, m);
                } catch (AnalyzerException e) {
                    bad++;
                    System.out.println("FAIL " + a + " " + m.name + m.desc + ": " + e.getMessage());
                }
            }
        }
        System.out.println(bad == 0 ? "verified " + args.length + " classes" : bad + " methods failed");
        System.exit(bad == 0 ? 0 : 1);
    }
}
