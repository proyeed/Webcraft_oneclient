import java.io.*;
import java.nio.*;
import java.nio.file.*;
import org.lwjgl.stb.*;

/**
 * Makes walksy's MSDF start-up SDF set exactly as MsdfFont$Builder.build() does (WalksyLib 2.0.7 bytecode):
 * scale = stbtt_ScaleForPixelHeight(info, 128), codepoints 32..126 (MsdfFont.ASCII_PRINTABLE),
 * stbtt_GetCodepointSDF(info, scale, cp, 12, (byte) -128, 10.625f, w, h, xoff, yoff), for the three walksy .otf fonts.
 * Compiled once against real LWJGL (reference, native stb_truetype) and once against the Webcraft stand-in.
 * Usage: SdfDump out.bin reps font1.otf [font2.otf ...]. Writes per glyph: font#, cp, w, h, xoff, yoff, w*h bytes.
 */
public class SdfDump {
    static IntBuffer ib() { return ByteBuffer.allocateDirect(4).order(ByteOrder.nativeOrder()).asIntBuffer(); }

    public static void main(String[] a) throws Exception {
        int reps = Integer.parseInt(a[1]);
        try (DataOutputStream out = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(a[0])))) {
            long total = 0;
            int glyphs = 0;
            long pixels = 0;
            for (int f = 2; f < a.length; f++) {
                byte[] bytes = Files.readAllBytes(Paths.get(a[f]));
                ByteBuffer data = ByteBuffer.allocateDirect(bytes.length);
                data.put(bytes).flip();
                STBTTFontinfo info = STBTTFontinfo.create();
                if (!STBTruetype.stbtt_InitFont(info, data)) throw new RuntimeException("InitFont " + a[f]);
                float scale = STBTruetype.stbtt_ScaleForPixelHeight(info, 128f);
                IntBuffer w = ib(), h = ib(), x = ib(), y = ib();
                long fontNs = 0;
                for (int cp = 32; cp < 127; cp++) {
                    ByteBuffer sdf = null;
                    long best = Long.MAX_VALUE;
                    for (int r = 0; r < reps; r++) {
                        if (sdf != null) STBTruetype.stbtt_FreeSDF(sdf);
                        w.put(0, 0); h.put(0, 0); x.put(0, 0); y.put(0, 0);
                        long t0 = System.nanoTime();
                        sdf = STBTruetype.stbtt_GetCodepointSDF(info, scale, cp, 12, (byte) -128, 10.625f, w, h, x, y);
                        best = Math.min(best, System.nanoTime() - t0);
                    }
                    fontNs += best;
                    out.writeInt(f - 2); out.writeInt(cp);
                    if (sdf == null) { out.writeInt(0); out.writeInt(0); out.writeInt(0); out.writeInt(0); continue; }
                    int ww = w.get(0), hh = h.get(0);
                    out.writeInt(ww); out.writeInt(hh); out.writeInt(x.get(0)); out.writeInt(y.get(0));
                    byte[] px = new byte[ww * hh];
                    sdf.get(0, px);
                    out.write(px);
                    STBTruetype.stbtt_FreeSDF(sdf);
                    glyphs++;
                    pixels += (long) ww * hh;
                }
                total += fontNs;
                System.out.printf("%s: %.1f ms (best of %d per glyph)%n", Paths.get(a[f]).getFileName(), fontNs / 1e6, reps);
            }
            System.out.printf("TOTAL %d glyphs, %d pixels, %.1f ms%n", glyphs, pixels, total / 1e6);
        }
    }
}
