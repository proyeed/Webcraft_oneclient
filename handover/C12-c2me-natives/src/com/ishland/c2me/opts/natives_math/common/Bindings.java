// C12 new version of C2ME's Bindings (decompiled from 0.4.2-alpha.0.73 with Vineflower, members unchanged) plus the 26.3 downcalls.
package com.ishland.c2me.opts.natives_math.common;

import java.lang.foreign.MemorySegment;
import java.lang.invoke.MethodHandle;

public class Bindings {
   private static final MethodHandle MH_c2me_natives_noise_perlin_double = bind(
      BindingsTemplate.c2me_natives_noise_perlin_double, "c2me_natives_noise_perlin_double"
   );
   private static final MethodHandle MH_c2me_natives_noise_perlin_double_ptr = bind(
      BindingsTemplate.c2me_natives_noise_perlin_double_ptr, "c2me_natives_noise_perlin_double"
   );
   private static final MethodHandle MH_c2me_natives_noise_perlin_double_batch = bind(
      BindingsTemplate.c2me_natives_noise_perlin_double_batch, "c2me_natives_noise_perlin_double_batch"
   );
   private static final MethodHandle MH_c2me_natives_noise_perlin_double_batch_partial_ptr = bind(
      BindingsTemplate.c2me_natives_noise_perlin_double_batch_ptr, "c2me_natives_noise_perlin_double_batch"
   );
   private static final MethodHandle MH_c2me_natives_noise_interpolated = bind(
      BindingsTemplate.c2me_natives_noise_interpolated, "c2me_natives_noise_interpolated"
   );
   private static final MethodHandle MH_c2me_natives_noise_interpolated_ptr = bind(
      BindingsTemplate.c2me_natives_noise_interpolated_ptr, "c2me_natives_noise_interpolated"
   );
   private static final MethodHandle MH_c2me_natives_end_islands_sample = bind(
      BindingsTemplate.c2me_natives_end_islands_sample, "c2me_natives_end_islands_sample"
   );
   private static final MethodHandle MH_c2me_natives_end_islands_sample_ptr = bind(
      BindingsTemplate.c2me_natives_end_islands_sample_ptr, "c2me_natives_end_islands_sample"
   );
   private static final MethodHandle MH_c2me_natives_biome_access_sample = bind(
      BindingsTemplate.c2me_natives_biome_access_sample, "c2me_natives_biome_access_sample"
   );
   private static final MethodHandle MH_c2me_natives_aquifer_refreshDistPosIdx = bind(
      BindingsTemplate.c2me_natives_aquifer_refreshDistPosIdx, "c2me_natives_aquifer_refreshDistPosIdx"
   );
   private static final MethodHandle MH_c2me_natives_aquifer_refreshDistPosIdx_ptr = bind(
      BindingsTemplate.c2me_natives_aquifer_refreshDistPosIdx_ptr, "c2me_natives_aquifer_refreshDistPosIdx"
   );
   private static final MethodHandle MH_c2me_natives_biome_search_tree_calc_args = bind(
      BindingsTemplate.c2me_natives_biome_search_tree_calc_args, "c2me_natives_biome_search_tree_calc_args"
   );
   private static final MethodHandle MH_c2me_natives_biome_search_tree_calc_args_ptr = bind(
      BindingsTemplate.c2me_natives_biome_search_tree_calc_args_ptr, "c2me_natives_biome_search_tree_calc_args"
   );

   // C12: 26.3 float noise kernels (natives\src\includes\noise263.h); templates in BindingsTemplate (C12 members)
   private static final MethodHandle MH_c2me_natives_noise_stack_263_get_ptr = bind(
      BindingsTemplate.c2me_natives_noise_stack_263_get_ptr, "c2me_natives_noise_stack_263_get"
   );
   private static final MethodHandle MH_c2me_natives_noise_stack_263_add_to_volume_ptr = bind(
      BindingsTemplate.c2me_natives_noise_stack_263_add_to_volume_ptr, "c2me_natives_noise_stack_263_add_to_volume"
   );
   private static final MethodHandle MH_c2me_natives_end_islands_263_sample_ptr = bind(
      BindingsTemplate.c2me_natives_end_islands_263_sample_ptr, "c2me_natives_end_islands_263_sample"
   );

   private static MethodHandle bind(MethodHandle template, String prefix) {
      return template.bindTo(NativeLoader.lookup.find(prefix + NativeLoader.currentMachineTarget.getSuffix()).get());
   }

   public static double c2me_natives_noise_perlin_double(MemorySegment data, double x, double y, double z) {
      try {
         return (double)MH_c2me_natives_noise_perlin_double.invokeExact((MemorySegment)data, (double)x, (double)y, (double)z);
      } catch (Throwable var8) {
         throw new RuntimeException(var8);
      }
   }

   public static double c2me_natives_noise_perlin_double(long data_ptr, double x, double y, double z) {
      try {
         return (double)MH_c2me_natives_noise_perlin_double_ptr.invokeExact((long)data_ptr, (double)x, (double)y, (double)z);
      } catch (Throwable var9) {
         throw new RuntimeException(var9);
      }
   }

   public static void c2me_natives_noise_perlin_double_batch(
      MemorySegment data, MemorySegment res, MemorySegment x, MemorySegment y, MemorySegment z, int length
   ) {
      try {
         MH_c2me_natives_noise_perlin_double_batch.invokeExact(
            (MemorySegment)data, (MemorySegment)res, (MemorySegment)x, (MemorySegment)y, (MemorySegment)z, (int)length
         );
      } catch (Throwable var7) {
         throw new RuntimeException(var7);
      }
   }

   public static void c2me_natives_noise_perlin_double_batch(long data_ptr, MemorySegment res, MemorySegment x, MemorySegment y, MemorySegment z, int length) {
      try {
         MH_c2me_natives_noise_perlin_double_batch_partial_ptr.invokeExact(
            (long)data_ptr, (MemorySegment)res, (MemorySegment)x, (MemorySegment)y, (MemorySegment)z, (int)length
         );
      } catch (Throwable var8) {
         throw new RuntimeException(var8);
      }
   }

   public static double c2me_natives_noise_interpolated(MemorySegment data, double x, double y, double z) {
      try {
         return (double)MH_c2me_natives_noise_interpolated.invokeExact((MemorySegment)data, (double)x, (double)y, (double)z);
      } catch (Throwable var8) {
         throw new RuntimeException(var8);
      }
   }

   public static double c2me_natives_noise_interpolated(long data_ptr, double x, double y, double z) {
      try {
         return (double)MH_c2me_natives_noise_interpolated_ptr.invokeExact((long)data_ptr, (double)x, (double)y, (double)z);
      } catch (Throwable var9) {
         throw new RuntimeException(var9);
      }
   }

   public static float c2me_natives_end_islands_sample(MemorySegment data, int x, int z) {
      try {
         return (float)MH_c2me_natives_end_islands_sample.invokeExact((MemorySegment)data, (int)x, (int)z);
      } catch (Throwable var4) {
         throw new RuntimeException(var4);
      }
   }

   public static float c2me_natives_end_islands_sample(long data_ptr, int x, int z) {
      try {
         return (float)MH_c2me_natives_end_islands_sample_ptr.invokeExact((long)data_ptr, (int)x, (int)z);
      } catch (Throwable var5) {
         throw new RuntimeException(var5);
      }
   }

   public static int c2me_natives_biome_access_sample(long seed, int x, int y, int z) {
      try {
         return (int)MH_c2me_natives_biome_access_sample.invokeExact((long)seed, (int)x, (int)y, (int)z);
      } catch (Throwable var6) {
         throw new RuntimeException(var6);
      }
   }

   public static void c2me_natives_aquifer_refreshDistPosIdx(
      MemorySegment packedBlockPositions, MemorySegment res, MemorySegment aquiferData, int x, int y, int z
   ) {
      try {
         MH_c2me_natives_aquifer_refreshDistPosIdx.invokeExact(
            (MemorySegment)packedBlockPositions, (MemorySegment)res, (MemorySegment)aquiferData, (int)x, (int)y, (int)z
         );
      } catch (Throwable var7) {
         throw new RuntimeException(var7);
      }
   }

   public static void c2me_natives_aquifer_refreshDistPosIdx(long packedBlockPositions_ptr, long res_ptr, long aquiferData_ptr, int x, int y, int z) {
      try {
         MH_c2me_natives_aquifer_refreshDistPosIdx_ptr.invokeExact((long)packedBlockPositions_ptr, (long)res_ptr, (long)aquiferData_ptr, (int)x, (int)y, (int)z);
      } catch (Throwable var10) {
         throw new RuntimeException(var10);
      }
   }

   public static int c2me_natives_biome_search_tree_calc_args(
      MemorySegment nodes, int nodes_c, int tree_depth, short p0, short p1, short p2, short p3, short p4, short p5, short p6
   ) {
      try {
         return (int)MH_c2me_natives_biome_search_tree_calc_args.invokeExact(
            (MemorySegment)nodes, (int)nodes_c, (int)tree_depth, (short)p0, (short)p1, (short)p2, (short)p3, (short)p4, (short)p5, (short)p6
         );
      } catch (Throwable var11) {
         throw new RuntimeException(var11);
      }
   }

   public static int c2me_natives_biome_search_tree_calc_args(
      long nodes_ptr, int nodes_c, int tree_depth, short p0, short p1, short p2, short p3, short p4, short p5, short p6
   ) {
      try {
         return (int)MH_c2me_natives_biome_search_tree_calc_args_ptr.invokeExact(
            (long)nodes_ptr, (int)nodes_c, (int)tree_depth, (short)p0, (short)p1, (short)p2, (short)p3, (short)p4, (short)p5, (short)p6
         );
      } catch (Throwable var12) {
         throw new RuntimeException(var12);
      }
   }

   public static float c2me_natives_noise_stack_263_get(long data_ptr, double x, double y, double z) {
      try {
         return (float)MH_c2me_natives_noise_stack_263_get_ptr.invokeExact((long)data_ptr, (double)x, (double)y, (double)z);
      } catch (Throwable var9) {
         throw new RuntimeException(var9);
      }
   }

   public static void c2me_natives_noise_stack_263_add_to_volume(
      long data_ptr, MemorySegment buf, int minX, int minY, int minZ, int stepX, int stepY, int stepZ, int sizeX, int sizeY, int sizeZ,
      double xzScale, double yScale, float amplitude, int overwrite
   ) {
      try {
         MH_c2me_natives_noise_stack_263_add_to_volume_ptr.invokeExact(
            (long)data_ptr, (MemorySegment)buf, (int)minX, (int)minY, (int)minZ, (int)stepX, (int)stepY, (int)stepZ, (int)sizeX, (int)sizeY,
            (int)sizeZ, (double)xzScale, (double)yScale, (float)amplitude, (int)overwrite
         );
      } catch (Throwable var20) {
         throw new RuntimeException(var20);
      }
   }

   public static float c2me_natives_end_islands_263_sample(long data_ptr, int blockX, int blockZ) {
      try {
         return (float)MH_c2me_natives_end_islands_263_sample_ptr.invokeExact((long)data_ptr, (int)blockX, (int)blockZ);
      } catch (Throwable var5) {
         throw new RuntimeException(var5);
      }
   }

   public static float c2me_natives_fnlGetNoise3D(MemorySegment state, double x, double y, double z) {
      throw new AbstractMethodError();
   }

   public static float c2me_natives_fnlGetNoise3D(long state_ptr, double x, double y, double z) {
      throw new AbstractMethodError();
   }
}
