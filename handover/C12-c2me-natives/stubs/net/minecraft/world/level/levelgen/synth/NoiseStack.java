package net.minecraft.world.level.levelgen.synth;
// C12 COMPILE-ONLY STUB of Webcraft's NoiseStack port class (beta.90 / beta.93): the 26.3 constructor is private and
// Layer is a protected nested record, so javac needs them visible to compile mixins that extend NoiseStack. Never
// shipped; the ported classes reference the real 26.3 classes by name (checked by StrictCheck against E90 / E93).
import net.minecraft.util.Interval;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
public class NoiseStack implements Noise {
   protected final Layer[] layers = null;
   public static SimdPerlinStackHook simdPerlinStackHook;
   public static SimdSmearedPerlinStackHook simdSmearedPerlinStackHook;
   protected NoiseStack() {}
   public Interval range() { return null; }
   public float get(double x, double y) { return 0; }
   public float get(double x, double y, double z) { return 0; }
   public void addToVolume(DensityBuffer b, DensityVolume v, double xz, double y, float a) {}
   public boolean fillVolumeSimd(DensityBuffer b, DensityVolume v, double xz, double y, float a) { return false; }
   public record Layer(Noise noise, double frequency, float amplitude) {}
   public interface SimdPerlinStackHook {
      boolean evalVolume(byte[][] p, double[] ox, double[] oy, double[] oz, double[] f, float[] a, DensityBuffer b, DensityVolume v, double xz, double y, float amp, boolean ow);
   }
   public interface SimdSmearedPerlinStackHook {
      boolean evalVolume(byte[][] p, double[] ox, double[] oy, double[] oz, double[] fu, double[] f, float[] a, DensityBuffer b, DensityVolume v, double xz, double y, float amp, boolean ow);
   }
}
