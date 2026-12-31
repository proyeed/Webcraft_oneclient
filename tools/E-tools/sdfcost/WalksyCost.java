import java.nio.*;
import java.nio.file.*;
import org.lwjgl.stb.*;

// Measures WalksyLib's MsdfFont.Builder bake (MsdfFont.java lines 495-602) on the A2 STB stand-in, read-only:
// stbtt_GetCodepointSDF(info, ScaleForPixelHeight(128), cp, 12, -128, 10.625) for ASCII printable, then 95x95 kern lookups.
public class WalksyCost {
    public static void main(String[] a) throws Exception {
        byte[] b = Files.readAllBytes(Paths.get(a[0]));
        ByteBuffer data = ByteBuffer.allocateDirect(b.length); data.put(b).flip();
        STBTTFontinfo info = STBTTFontinfo.create();
        if (!STBTruetype.stbtt_InitFont(info, data)) { System.out.println("init failed"); return; }
        float scale = STBTruetype.stbtt_ScaleForPixelHeight(info, 128f);
        IntBuffer w = IntBuffer.allocate(1), h = IntBuffer.allocate(1), x = IntBuffer.allocate(1), y = IntBuffer.allocate(1);
        long px = 0, t0 = System.nanoTime();
        for (int cp = 32; cp < 127; cp++) {
            ByteBuffer bm = STBTruetype.stbtt_GetCodepointSDF(info, scale, cp, 12, (byte) -128, 10.625f, w, h, x, y);
            if (bm != null) { px += (long) w.get(0) * h.get(0); STBTruetype.stbtt_FreeSDF(bm); }
        }
        long t1 = System.nanoTime(); int k = 0;
        for (int i = 32; i < 127; i++) for (int j = 32; j < 127; j++) k += STBTruetype.stbtt_GetCodepointKernAdvance(info, i, j);
        long t2 = System.nanoTime();
        System.out.printf("sdf %d ms (%d px) kern %d ms (sum %d)%n", (t1 - t0) / 1000000, px, (t2 - t1) / 1000000, k);
    }
}
