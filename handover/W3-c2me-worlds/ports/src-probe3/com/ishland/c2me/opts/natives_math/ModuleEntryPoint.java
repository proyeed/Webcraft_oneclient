package com.ishland.c2me.opts.natives_math;

// W3 TEST ONLY (never shipped): C2ME's ModuleEntryPoint unchanged, plus, when the module is enabled, a one-time
// browser check of the native biome-access kernel against 26.3's own Java path (the vanilla 8-corner loop over
// BiomeManager.getFiddledDistance, the loop C2ME's MixinBiomeAccess replaces), bit for bit on the chosen corner, and
// a timing of both. Printed as [W3-NATIVES] lines.
import com.ishland.c2me.base.common.config.ConfigSystem.ConfigAccessor;
import com.ishland.c2me.opts.natives_math.common.Bindings;
import java.lang.reflect.Method;
import java.util.Random;

public class ModuleEntryPoint {
   public static final boolean allowAVX512 = new ConfigAccessor()
      .key("vanillaWorldGenOptimizations.nativeAcceleration.allowAVX512")
      .comment(
         "Enable the use of AVX512 for native acceleration\n\nCurrently, AVX512 implementation is generally slower than AVX2 implementations.\nIf you ever decide to enable this, make sure you have verified that\nAVX512 implementations are faster on your machine.\n"
      )
      .getBoolean(false, false);
   private static final boolean enabled;

   static {
      System.setProperty("com.ishland.c2me.opts.natives_math.duringGameInit", "true");
      boolean configured = new ConfigAccessor()
         .key("vanillaWorldGenOptimizations.nativeAcceleration.enabled")
         .comment("Enable the use of bundled native libraries to accelerate world generation\n")
         .getBoolean(true, false);
      boolean actuallyEnabled = false;
      if (configured) {
         try {
            actuallyEnabled = Class.forName("com.ishland.c2me.opts.natives_math.common.NativeLoader").getField("lookup").get(null) != null;
         } catch (Throwable t) {
            t.printStackTrace();
         }
      }

      enabled = actuallyEnabled;
      System.out.println("[W3-NATIVES] natives-math enabled=" + enabled);
      if (enabled) {
         try {
            w3Check();
         } catch (Throwable t) {
            System.out.println("[W3-NATIVES] check failed: " + t);
            t.printStackTrace();
         }
      }
   }

   private static void w3Check() throws Throwable {
      Method fd = Class.forName("net.minecraft.world.level.biome.BiomeManager")
         .getDeclaredMethod("getFiddledDistance", long.class, int.class, int.class, int.class, double.class, double.class, double.class);
      fd.setAccessible(true);
      int n = 20000;
      long[] seeds = new long[n];
      int[] xs = new int[n], ys = new int[n], zs = new int[n], java = new int[n], nat = new int[n];
      Random r = new Random(263);
      for (int c = 0; c < n; c++) {
         seeds[c] = r.nextLong();
         xs[c] = r.nextInt(60_000_000) - 30_000_000;
         ys[c] = r.nextInt(448) - 64;
         zs[c] = r.nextInt(60_000_000) - 30_000_000;
      }
      long t0 = System.nanoTime();
      for (int c = 0; c < n; c++) {
         int i = xs[c] - 2, j = ys[c] - 2, k = zs[c] - 2, l = i >> 2, m = j >> 2, o = k >> 2;
         double d = (i & 3) / 4.0, e = (j & 3) / 4.0, f = (k & 3) / 4.0;
         int best = 0;
         double g = Double.POSITIVE_INFINITY;
         for (int p = 0; p < 8; p++) {
            boolean bx = (p & 4) == 0, by = (p & 2) == 0, bz = (p & 1) == 0;
            double s = (double)fd.invoke(null, seeds[c], bx ? l : l + 1, by ? m : m + 1, bz ? o : o + 1, bx ? d : d - 1.0, by ? e : e - 1.0, bz ? f : f - 1.0);
            if (g > s) {
               best = p;
               g = s;
            }
         }
         java[c] = best;
      }
      long t1 = System.nanoTime();
      for (int c = 0; c < n; c++) {
         nat[c] = Bindings.c2me_natives_biome_access_sample(seeds[c], xs[c], ys[c], zs[c]) & 7;
      }
      long t2 = System.nanoTime();
      int diff = 0;
      for (int c = 0; c < n; c++) if (java[c] != nat[c]) diff++;
      System.out.println("[W3-NATIVES] biome access: " + n + " cases, " + diff + " mismatches; 26.3 Java path (reflection) "
         + (t1 - t0) / 1000 + " us, C2ME native (wasm via java.lang.foreign) " + (t2 - t1) / 1000 + " us");
   }

}
