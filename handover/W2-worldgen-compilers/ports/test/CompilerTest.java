import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import java.util.function.BooleanSupplier;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.PositionalRandomFactory;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import org.codeberg.zenxarch.matcomp.compiler.cw.MaterialRuleClassWriter;
import org.codeberg.zenxarch.matcomp.util.AllocFreeRandom;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.commons.ClassRemapper;
import org.objectweb.asm.commons.SimpleRemapper;

/**
 * Task W2 offline check (desktop JVM, Webcraft v30 26.3 classes + the W2 zmatcomp port classes).
 *  1. Random flat programs (nested condition blocks, NOT conditions, leaf rules returning a block or null, block
 *     results): a reference tree walk, the interpreter (PreCompileBlockStateRule) and the class MaterialRuleClassWriter
 *     writes must return the same block for every input. BlockState cannot be created without a Minecraft bootstrap,
 *     so both classes are loaded with BlockState -> CompilerTest$S and RuleEvaluator -> CompilerTest$R remapped
 *     (ASM SimpleRemapper); the code under test is otherwise byte-for-byte what ships.
 *  2. zmatcomp's vertical-gradient random: AllocFreeRandom.nextFloatXoroshiro / nextFloatChecked ==
 *     factory.at(x, y, z).nextFloat() for Xoroshiro and Legacy factories.
 */
public class CompilerTest {
    public static final class S { final int id; S(int id) { this.id = id; } public String toString() { return "S" + id; } }
    public interface R { S tryApply(int x, int y, int z); }

    static int fails = 0, checks = 0;
    static void check(boolean ok, String what) { checks++; if (!ok) { fails++; if (fails < 20) System.out.println("FAIL " + what); } }

    static final Map<String, String> MAP = Map.of(
        "net/minecraft/world/level/block/state/BlockState", "CompilerTest$S",
        "net/minecraft/world/level/levelgen/material/rule/RuleEvaluator", "CompilerTest$R");
    static byte[] remap(byte[] b) {
        ClassWriter cw = new ClassWriter(0);
        new ClassReader(b).accept(new ClassRemapper(cw, new SimpleRemapper(MAP)), 0);
        return cw.toByteArray();
    }
    static final class Loader extends ClassLoader {
        Loader() { super(CompilerTest.class.getClassLoader()); }
        Class<?> def(byte[] b) { return defineClass(null, b, 0, b.length); }
    }

    interface Step {}
    record Leaf(int idx) implements Step {}
    record State(int idx) implements Step {}
    record Cond(int idx, boolean neg, List<Step> body) implements Step {}
    static Random rnd = new Random(42);
    static int nConds, nRules, nStates;
    static List<Step> gen(int depth) {
        List<Step> out = new ArrayList<>();
        int n = 1 + rnd.nextInt(4);
        for (int i = 0; i < n; i++) {
            int t = rnd.nextInt(depth > 3 ? 2 : 5);
            if (t == 0) out.add(new Leaf(nRules++));
            else if (t == 1) { out.add(new State(nStates++)); break; } // a block result ends a sequence (collectSequenceRules)
            else out.add(new Cond(nConds++, rnd.nextBoolean(), gen(depth + 1)));
        }
        return out;
    }
    static void emit(List<Step> steps, List<Integer> p) {
        for (Step s : steps) {
            if (s instanceof Leaf l) { p.add(0); p.add(l.idx); }
            else if (s instanceof State st) { p.add(1); p.add(st.idx); }
            else if (s instanceof Cond c) { p.add(c.neg ? 6 : 3); p.add(c.idx); int at = p.size(); p.add(0); emit(c.body, p); p.set(at, p.size()); }
        }
    }
    static S ref(List<Step> steps, boolean[] cv, S[] rv, S[] sv) {
        for (Step s : steps) {
            if (s instanceof Leaf l) { if (rv[l.idx] != null) return rv[l.idx]; }
            else if (s instanceof State st) return sv[st.idx];
            else if (s instanceof Cond c) { if (cv[c.idx] != c.neg) { S b = ref(c.body, cv, rv, sv); if (b != null) return b; } }
        }
        return null;
    }

    public static void main(String[] a) throws Throwable {
        Path classes = Path.of(a[0]);
        Loader loader = new Loader();
        Class<?> interpClass = loader.def(remap(Files.readAllBytes(classes.resolve("org/codeberg/zenxarch/matcomp/compiler/PreCompileBlockStateRule.class"))));
        Constructor<?> interpCtor = interpClass.getConstructors()[0];
        Method rTry = R.class.getMethod("tryApply", int.class, int.class, int.class);
        S[] pool = new S[8];
        for (int i = 0; i < pool.length; i++) pool[i] = new S(i);
        int programs = 0, evals = 0, maxLen = 0;
        for (int t = 0; t < 400; t++) {
            nConds = nRules = nStates = 0;
            List<Step> tree = gen(0);
            List<Integer> pl = new ArrayList<>(); emit(tree, pl);
            int[] program = pl.stream().mapToInt(Integer::intValue).toArray();
            maxLen = Math.max(maxLen, program.length);
            boolean[] cv = new boolean[nConds]; S[] rv = new S[nRules]; S[] sv = new S[nStates];
            ConditionEvaluator[] conds = new ConditionEvaluator[nConds];
            for (int i = 0; i < nConds; i++) { int k = i; conds[i] = () -> cv[k]; }
            R[] rules = new R[nRules];
            for (int i = 0; i < nRules; i++) { int k = i; rules[i] = (x, y, z) -> rv[k]; }
            Object[] consts = new Object[nStates];
            for (int i = 0; i < nStates; i++) { sv[i] = pool[rnd.nextInt(pool.length)]; consts[i] = sv[i]; }
            R interp = (R)interpCtor.newInstance(program, conds, rules, consts, null);
            Class<?> gen = loader.def(remap(MaterialRuleClassWriter.compile(program)));
            R compiled = (R)gen.getConstructors()[0].newInstance(conds, rules, consts, null);
            programs++;
            for (int e = 0; e < 200; e++) {
                for (int i = 0; i < nConds; i++) cv[i] = rnd.nextBoolean();
                for (int i = 0; i < nRules; i++) rv[i] = rnd.nextInt(3) == 0 ? pool[rnd.nextInt(pool.length)] : null;
                S want = ref(tree, cv, rv, sv);
                check(interp.tryApply(1, 2, 3) == want, "interpreter " + Arrays.toString(program));
                check(compiled.tryApply(1, 2, 3) == want, "compiled " + Arrays.toString(program));
                evals++;
            }
        }
        System.out.println("programs " + programs + " (longest " + maxLen + " ints), evaluations " + evals + " each for interpreter and compiled class");

        RandomSource seedRng = new XoroshiroRandomSource(777L);
        int rnds = 0;
        for (int w = 0; w < 50; w++) {
            long seed = seedRng.nextLong();
            PositionalRandomFactory xf = new XoroshiroRandomSource(seed).forkPositional();
            PositionalRandomFactory lf = new LegacyRandomSource(seed).forkPositional();
            XoroshiroRandomSource.XoroshiroPositionalRandomFactory x2 = (XoroshiroRandomSource.XoroshiroPositionalRandomFactory)xf;
            LegacyRandomSource.LegacyPositionalRandomFactory l2 = (LegacyRandomSource.LegacyPositionalRandomFactory)lf;
            for (int i = 0; i < 4000; i++) {
                int x = seedRng.nextInt(60000000) - 30000000, y = seedRng.nextInt(4064) - 2032, z = seedRng.nextInt(60000000) - 30000000;
                check(Float.floatToIntBits(AllocFreeRandom.nextFloatXoroshiro(x2.seedLo, x2.seedHi, x, y, z)) == Float.floatToIntBits(xf.at(x, y, z).nextFloat()), "xoroshiro nextFloat");
                check(Float.floatToIntBits(AllocFreeRandom.nextFloatChecked(l2.seed, x, y, z)) == Float.floatToIntBits(lf.at(x, y, z).nextFloat()), "legacy nextFloat");
                rnds++;
            }
        }
        System.out.println("vertical-gradient randoms " + rnds + " positions x 2 factories");
        System.out.println(fails == 0 ? "ALL EQUAL (" + checks + " checks)" : "FAILURES " + fails + " of " + checks);
    }
}
