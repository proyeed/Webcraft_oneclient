package com.ishland.c2me.opts.natives_math.common;

// C12 new version of C2ME's TrackingVH for 26.3: MixinDoublePerlinNoiseSampler's sample counter (c2me$sampledCount)
// now lives on 26.3's NoiseStack.Perlin (the stack NormalNoise.create builds; 26.2: on NormalNoise itself).
// NoiseStack.Perlin is a private nested class, so the handle is found through a private lookup in that class.
// The FastNoiseConfig handle is unchanged.
import com.ishland.c2me.base.common.integration.lithostitched.FNLBindings;
import com.ishland.c2me.opts.natives_math.common.ducks.INativePointer;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.VarHandle;

public class TrackingVH {
   public static final int THRESHOLD = 65536;
   public static final VarHandle VH_DoublePerlinNoiseSampler;
   public static final VarHandle VH_FastNoiseConfig;

   static {
      try {
         Class<?> perlinStack = Class.forName("net.minecraft.world.level.levelgen.synth.NoiseStack$Perlin");
         VH_DoublePerlinNoiseSampler = MethodHandles.privateLookupIn(perlinStack, MethodHandles.lookup())
            .findVarHandle(perlinStack, "c2me$sampledCount", int.class);
         if (FNLBindings.CLASS_FastNoiseConfig != null && INativePointer.class.isAssignableFrom(FNLBindings.CLASS_FastNoiseConfig)) {
            VH_FastNoiseConfig = MethodHandles.lookup().findVarHandle(FNLBindings.CLASS_FastNoiseConfig, "c2me$sampledCount", int.class);
         } else {
            VH_FastNoiseConfig = null;
         }
      } catch (IllegalAccessException | NoSuchFieldException | ClassNotFoundException var1) {
         throw new RuntimeException(var1);
      }
   }
}
