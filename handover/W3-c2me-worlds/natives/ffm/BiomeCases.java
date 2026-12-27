import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Random;

/**
 * W3: the Java side of the natives-math bit-exactness check for c2me_natives_biome_access_sample. For random zoom
 * seeds and block positions it computes the corner index the vanilla getBiome loop picks (C2ME's MixinBiomeAccess
 * replaces exactly that loop with the native call): for p = 0..7 the corner (bit 4 = x+1, 2 = y+1, 1 = z+1),
 * distance = 26.3's own BiomeManager.getFiddledDistance (Webcraft v30's class, called by reflection), keep the first
 * strict minimum (vanilla's `if (g > s)`). Writes biome-cases.json ([seed, x, y, z] per case) and biome-java.json
 * (the indices). usage: java BiomeCases <dir> <count>
 */
public class BiomeCases {
    public static void main(String[] a) throws Exception {
        Path dir = Path.of(a[0]);
        int n = Integer.parseInt(a[1]);
        Class<?> bm = Class.forName("net.minecraft.world.level.biome.BiomeManager");
        Method fd = bm.getDeclaredMethod("getFiddledDistance", long.class, int.class, int.class, int.class, double.class, double.class, double.class);
        fd.setAccessible(true);
        Random r = new Random(263);
        StringBuilder cases = new StringBuilder("["), java = new StringBuilder("[");
        for (int c = 0; c < n; c++) {
            long seed = c % 7 == 0 ? (long)(c * 31) : r.nextLong();
            int x = r.nextInt(60_000_000) - 30_000_000, y = r.nextInt(448) - 64, z = r.nextInt(60_000_000) - 30_000_000;
            if (c % 5 == 0) { x = r.nextInt(64) - 32; z = r.nextInt(64) - 32; }
            int i = x - 2, j = y - 2, k = z - 2, l = i >> 2, m = j >> 2, o2 = k >> 2;
            double d = (i & 3) / 4.0, e = (j & 3) / 4.0, f = (k & 3) / 4.0;
            int best = 0;
            double g = Double.POSITIVE_INFINITY;
            for (int p = 0; p < 8; p++) {
                boolean bx = (p & 4) == 0, by = (p & 2) == 0, bz = (p & 1) == 0;
                double s = (double)fd.invoke(null, seed, bx ? l : l + 1, by ? m : m + 1, bz ? o2 : o2 + 1, bx ? d : d - 1.0, by ? e : e - 1.0, bz ? f : f - 1.0);
                if (g > s) { best = p; g = s; }
            }
            if (c > 0) { cases.append(','); java.append(','); }
            cases.append('[').append('"').append(seed).append('"').append(',').append(x).append(',').append(y).append(',').append(z).append(']');
            java.append(best);
        }
        Files.writeString(dir.resolve("biome-cases.json"), cases.append(']').toString());
        Files.writeString(dir.resolve("biome-java.json"), java.append(']').toString());
        System.out.println("wrote " + n + " cases");
    }
}
