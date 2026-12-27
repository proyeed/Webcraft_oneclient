package com.ishland.c2me.opts.natives_math.common;

// C12: the 26.3 members of C2ME's BindingsTemplate. This class is NOT shipped under this name: tools\MergeTemplate
// copies its fields, methods and static initializer into C2ME's own BindingsTemplate class (original bytes kept,
// members appended), renaming BindingsTemplate263 -> BindingsTemplate. So in the game these are
// BindingsTemplate.c2me_natives_noise_stack_263_get_ptr, BindingsTemplate.noise_stack_263$create, ...
//
// Data layouts match natives\src\includes\noise263.h (noise_stack_263_t, noise_stack_263_layer_t, end_islands_263_t).

import java.lang.foreign.Arena;
import java.lang.foreign.FunctionDescriptor;
import java.lang.foreign.Linker.Option;
import java.lang.foreign.MemoryLayout;
import java.lang.foreign.MemoryLayout.PathElement;
import java.lang.foreign.MemorySegment;
import java.lang.foreign.StructLayout;
import java.lang.foreign.ValueLayout;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.VarHandle;

public class BindingsTemplate263 {
   // float c2me_natives_noise_stack_263_get(const noise_stack_263_t *data, double x, double y, double z)
   public static final MethodHandle c2me_natives_noise_stack_263_get_ptr = NativeLoader.linker
      .downcallHandle(
         FunctionDescriptor.of(ValueLayout.JAVA_FLOAT, ValueLayout.JAVA_LONG, ValueLayout.JAVA_DOUBLE, ValueLayout.JAVA_DOUBLE, ValueLayout.JAVA_DOUBLE),
         Option.critical(false)
      );
   // void c2me_natives_noise_stack_263_add_to_volume(data, float *buf, minX, minY, minZ, stepX, stepY, stepZ,
   //                                                  sizeX, sizeY, sizeZ, double xzScale, double yScale, float amplitude, int overwrite)
   // critical(true): buf is a heap segment over DensityBuffer's float[] (copied in and out around the call by the
   // browser's java.lang.foreign, passed directly by the desktop JVM).
   public static final MethodHandle c2me_natives_noise_stack_263_add_to_volume_ptr = NativeLoader.linker
      .downcallHandle(
         FunctionDescriptor.ofVoid(
            ValueLayout.JAVA_LONG, ValueLayout.ADDRESS,
            ValueLayout.JAVA_INT, ValueLayout.JAVA_INT, ValueLayout.JAVA_INT,
            ValueLayout.JAVA_INT, ValueLayout.JAVA_INT, ValueLayout.JAVA_INT,
            ValueLayout.JAVA_INT, ValueLayout.JAVA_INT, ValueLayout.JAVA_INT,
            ValueLayout.JAVA_DOUBLE, ValueLayout.JAVA_DOUBLE, ValueLayout.JAVA_FLOAT, ValueLayout.JAVA_INT
         ),
         Option.critical(true)
      );
   // float c2me_natives_end_islands_263_sample(const end_islands_263_t *data, int blockX, int blockZ)
   public static final MethodHandle c2me_natives_end_islands_263_sample_ptr = NativeLoader.linker
      .downcallHandle(FunctionDescriptor.of(ValueLayout.JAVA_FLOAT, ValueLayout.JAVA_LONG, ValueLayout.JAVA_INT, ValueLayout.JAVA_INT), Option.critical(false));

   public static final StructLayout noise_stack_263 = MemoryLayout.structLayout(
         ValueLayout.JAVA_INT.withName("count"),
         ValueLayout.JAVA_INT.withName("kind"),
         ValueLayout.JAVA_INT.withName("farlands"),
         MemoryLayout.sequenceLayout(13L, ValueLayout.JAVA_INT).withName("pad")
      )
      .withByteAlignment(64L)
      .withName("noise_stack_263_t");
   public static final StructLayout noise_stack_263_layer = MemoryLayout.structLayout(
         ValueLayout.JAVA_DOUBLE.withName("offsetX"),
         ValueLayout.JAVA_DOUBLE.withName("offsetY"),
         ValueLayout.JAVA_DOUBLE.withName("offsetZ"),
         ValueLayout.JAVA_DOUBLE.withName("frequency"),
         ValueLayout.JAVA_DOUBLE.withName("fudgeYScale"),
         ValueLayout.JAVA_FLOAT.withName("amplitude"),
         MemoryLayout.sequenceLayout(5L, ValueLayout.JAVA_INT).withName("pad")
      )
      .withName("noise_stack_263_layer_t");
   public static final StructLayout end_islands_263 = MemoryLayout.structLayout(
         ValueLayout.JAVA_DOUBLE.withName("offsetX"),
         ValueLayout.JAVA_DOUBLE.withName("offsetY"),
         ValueLayout.JAVA_DOUBLE.withName("offsetZ"),
         MemoryLayout.sequenceLayout(10L, ValueLayout.JAVA_INT).withName("pad")
      )
      .withByteAlignment(64L)
      .withName("end_islands_263_t");
   public static final VarHandle noise_stack_263$count = noise_stack_263.varHandle(PathElement.groupElement("count"));
   public static final VarHandle noise_stack_263$kind = noise_stack_263.varHandle(PathElement.groupElement("kind"));
   public static final VarHandle noise_stack_263$farlands = noise_stack_263.varHandle(PathElement.groupElement("farlands"));

   public static final int NOISE_STACK_263_KIND_PERLIN = 0;
   public static final int NOISE_STACK_263_KIND_SMEARED = 1;

   // 26.3 NoiseStack.Perlin / NoiseStack.SmearedPerlin state (Webcraft's port class keeps every layer's
   // GradientNoise perms / offsets, the layer frequency / amplitude and, for SmearedPerlinNoise, fudgeYScale).
   public static MemorySegment noise_stack_263$create(
      Arena arena, byte[][] perms, double[] offsetX, double[] offsetY, double[] offsetZ, double[] frequencies, float[] amplitudes,
      double[] fudgeYScales, int kind, boolean farlands
   ) {
      int count = perms.length;
      long layerSize = noise_stack_263_layer.byteSize();
      long layersOffset = noise_stack_263.byteSize();
      long permsOffset = layersOffset + layerSize * count;
      MemorySegment data = arena.allocate(permsOffset + 256L * count, 64L);
      noise_stack_263$count.set(data, 0L, count);
      noise_stack_263$kind.set(data, 0L, kind);
      noise_stack_263$farlands.set(data, 0L, farlands ? 1 : 0);
      long oX = noise_stack_263_layer.byteOffset(PathElement.groupElement("offsetX"));
      long oY = noise_stack_263_layer.byteOffset(PathElement.groupElement("offsetY"));
      long oZ = noise_stack_263_layer.byteOffset(PathElement.groupElement("offsetZ"));
      long oF = noise_stack_263_layer.byteOffset(PathElement.groupElement("frequency"));
      long oU = noise_stack_263_layer.byteOffset(PathElement.groupElement("fudgeYScale"));
      long oA = noise_stack_263_layer.byteOffset(PathElement.groupElement("amplitude"));
      for (int i = 0; i < count; i++) {
         long base = layersOffset + layerSize * i;
         data.set(ValueLayout.JAVA_DOUBLE, base + oX, offsetX[i]);
         data.set(ValueLayout.JAVA_DOUBLE, base + oY, offsetY[i]);
         data.set(ValueLayout.JAVA_DOUBLE, base + oZ, offsetZ[i]);
         data.set(ValueLayout.JAVA_DOUBLE, base + oF, frequencies[i]);
         data.set(ValueLayout.JAVA_DOUBLE, base + oU, fudgeYScales != null ? fudgeYScales[i] : 0.0);
         data.set(ValueLayout.JAVA_FLOAT, base + oA, amplitudes[i]);
         MemorySegment.copy(MemorySegment.ofArray(perms[i]), 0L, data, permsOffset + 256L * i, 256L);
      }
      VarHandle.fullFence();
      return data;
   }

   // 26.3 EndIslandFunction.Sampler's SimplexNoise (GradientNoise perms and offsets)
   public static MemorySegment end_islands_263$create(Arena arena, byte[] perms, double offsetX, double offsetY, double offsetZ) {
      long permsOffset = end_islands_263.byteSize();
      MemorySegment data = arena.allocate(permsOffset + 256L, 64L);
      data.set(ValueLayout.JAVA_DOUBLE, end_islands_263.byteOffset(PathElement.groupElement("offsetX")), offsetX);
      data.set(ValueLayout.JAVA_DOUBLE, end_islands_263.byteOffset(PathElement.groupElement("offsetY")), offsetY);
      data.set(ValueLayout.JAVA_DOUBLE, end_islands_263.byteOffset(PathElement.groupElement("offsetZ")), offsetZ);
      MemorySegment.copy(MemorySegment.ofArray(perms), 0L, data, permsOffset, 256L);
      VarHandle.fullFence();
      return data;
   }
}
