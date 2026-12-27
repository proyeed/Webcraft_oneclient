// C12: the same case files as test\run-wasm.mjs, driven through C2ME's REAL Bindings class (C12 version) and the
// MERGED BindingsTemplate on the desktop JVM's java.lang.foreign, against the C12 kernels built for x86_64. Checks the
// downcall descriptors / invokeExact types the mixins use, the heap-segment volume call (MemorySegment.ofArray(float[])
// .asSlice, as the mixins pass DensityBuffer's array), and bit-exactness on a second compiler target.
import com.ishland.c2me.opts.natives_math.common.Bindings;
import java.io.*;
import java.lang.foreign.*;
import java.nio.*;
import java.nio.file.*;
public class DesktopBindings {
    public static void main(String[] a) throws Exception {
        ByteBuffer b = ByteBuffer.wrap(Files.readAllBytes(Path.of(a[0]))).order(ByteOrder.LITTLE_ENDIAN);
        long pts = 0, pm = 0, vals = 0, vm = 0, ends = 0, em = 0;
        try (Arena arena = Arena.ofConfined()) {
            for (;;) {
                int type = b.get();
                if (type == 0) break;
                int len = b.getInt(); byte[] d = new byte[len]; b.get(d);
                MemorySegment data = arena.allocate(len, 64); data.copyFrom(MemorySegment.ofArray(d));
                long ptr = data.address();
                int n = b.getInt();
                if (type == 1) for (int i = 0; i < n; i++) {
                    double x = b.getDouble(), y = b.getDouble(), z = b.getDouble(); int exp = b.getInt();
                    pts++; if (Float.floatToRawIntBits(Bindings.c2me_natives_noise_stack_263_get(ptr, x, y, z)) != exp) pm++;
                } else if (type == 2) for (int v = 0; v < n; v++) {
                    int sx = b.getInt(), sy = b.getInt(), sz = b.getInt(), mx = b.getInt(), my = b.getInt(), mz = b.getInt(), stx = b.getInt(), sty = b.getInt(), stz = b.getInt();
                    double xz = b.getDouble(), ys = b.getDouble(); float amp = b.getFloat(); int ow = b.getInt(), total = b.getInt();
                    float[] arr = new float[total + 3]; // larger than the volume, as a pooled DensityBuffer's array can be
                    for (int i = 0; i < total; i++) arr[i] = b.getFloat();
                    Bindings.c2me_natives_noise_stack_263_add_to_volume(ptr, MemorySegment.ofArray(arr).asSlice(0L, total * 4L), mx, my, mz, stx, sty, stz, sx, sy, sz, xz, ys, amp, 0);
                    for (int i = 0; i < total; i++) { vals++; if (Float.floatToRawIntBits(arr[i]) != b.getInt()) vm++; }
                } else if (type == 3) for (int i = 0; i < n; i++) {
                    int bx = b.getInt(), bz = b.getInt(), exp = b.getInt();
                    ends++; if (Float.floatToRawIntBits(Bindings.c2me_natives_end_islands_263_sample(ptr, bx, bz)) != exp) em++;
                }
            }
        }
        System.out.println("desktop x86_64 via Bindings: stack points " + pts + " mismatches " + pm + "; volume values " + vals + " mismatches " + vm + "; end points " + ends + " mismatches " + em);
        System.exit(pm + vm + em == 0 ? 0 : 1);
    }
}
