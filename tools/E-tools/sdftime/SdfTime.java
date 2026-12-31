import java.nio.ByteBuffer;
import java.nio.IntBuffer;
import java.nio.file.*;
import org.lwjgl.stb.*;

/** Times WalksyLib's MsdfFont.Builder.buildFromFont glyph loop on the stand-in: scale for 128 px, SDF padding 12,
 *  onedge -128, pixel_dist_scale 10.625, chars 32..126 (MsdfFont's charset loop), for one .otf file. */
public class SdfTime {
    public static void main(String[] a) throws Exception {
        byte[] bytes = Files.readAllBytes(Path.of(a[0]));
        ByteBuffer data = ByteBuffer.allocateDirect(bytes.length).put(bytes).flip();
        STBTTFontinfo info = STBTTFontinfo.malloc();
        if (!STBTruetype.stbtt_InitFont(info, data)) throw new AssertionError("init");
        float scale = STBTruetype.stbtt_ScaleForPixelHeight(info, 128.0F);
        IntBuffer wb = IntBuffer.allocate(1), hb = IntBuffer.allocate(1), xb = IntBuffer.allocate(1), yb = IntBuffer.allocate(1);
        long t0 = System.nanoTime(); long px = 0; int n = 0;
        for (int cp = 32; cp < 127; cp++) {
            ByteBuffer bm = STBTruetype.stbtt_GetCodepointSDF(info, scale, cp, 12, (byte) -128, 10.625F, wb, hb, xb, yb);
            if (bm != null) { px += (long) wb.get(0) * hb.get(0); n++; }
            if (cp == 33) System.out.println("first 2 glyphs " + (System.nanoTime() - t0) / 1000000 + " ms");
        }
        System.out.println(a[0].replaceAll(".*[\\\\/]", "") + ": " + n + " glyphs, " + px + " SDF pixels, " + (System.nanoTime() - t0) / 1000000 + " ms (desktop JVM)");
    }
}
