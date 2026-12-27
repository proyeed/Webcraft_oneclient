// C12: loads the MERGED BindingsTemplate (C2ME original + C12 members) on the desktop JVM (test-only NativeLoader stub
// for the linker) and checks: the original static initializer still runs (26.2 layouts / handles present), the C12
// members exist, and BindingsTemplate.noise_stack_263$create / end_islands_263$create write the same bytes as the
// BindingsTemplate263 source the offline test used.
import com.ishland.c2me.opts.natives_math.common.*;
import java.lang.foreign.*;
import java.util.*;
public class TemplateCheck {
    public static void main(String[] a) throws Exception {
        Random r = new Random(5);
        try (Arena arena = Arena.ofConfined()) {
            int n = 7; byte[][] p = new byte[n][256]; double[] ox = new double[n], oy = new double[n], oz = new double[n], f = new double[n], fu = new double[n]; float[] am = new float[n];
            for (int i = 0; i < n; i++) { r.nextBytes(p[i]); ox[i] = r.nextDouble(); oy[i] = r.nextDouble(); oz[i] = r.nextDouble(); f[i] = r.nextDouble(); fu[i] = r.nextDouble(); am[i] = r.nextFloat(); }
            byte[] m1 = BindingsTemplate.noise_stack_263$create(arena, p, ox, oy, oz, f, am, fu, 1, false).toArray(ValueLayout.JAVA_BYTE);
            byte[] m2 = BindingsTemplate263.noise_stack_263$create(arena, p, ox, oy, oz, f, am, fu, 1, false).toArray(ValueLayout.JAVA_BYTE);
            byte[] e1 = BindingsTemplate.end_islands_263$create(arena, p[0], 0.0, 0.0, 0.0).toArray(ValueLayout.JAVA_BYTE);
            byte[] e2 = BindingsTemplate263.end_islands_263$create(arena, p[0], 0.0, 0.0, 0.0).toArray(ValueLayout.JAVA_BYTE);
            System.out.println("stack layout bytes equal: " + Arrays.equals(m1, m2) + " (" + m1.length + " bytes)");
            System.out.println("end layout bytes equal: " + Arrays.equals(e1, e2) + " (" + e1.length + " bytes)");
        }
        System.out.println("original 26.2 members still initialized: double_octave_sampler_data " + BindingsTemplate.double_octave_sampler_data.byteSize()
            + " bytes, interpolated_noise_sampler " + BindingsTemplate.interpolated_noise_sampler.byteSize() + " bytes, biome_access handle " + (BindingsTemplate.c2me_natives_biome_access_sample != null));
        System.out.println("C12 handles: " + BindingsTemplate.c2me_natives_noise_stack_263_get_ptr.type() + " | " + BindingsTemplate.c2me_natives_noise_stack_263_add_to_volume_ptr.type() + " | " + BindingsTemplate.c2me_natives_end_islands_263_sample_ptr.type());
    }
}
