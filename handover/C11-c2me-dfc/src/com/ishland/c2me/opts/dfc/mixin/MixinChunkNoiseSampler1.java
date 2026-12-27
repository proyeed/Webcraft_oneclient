package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinChunkNoiseSampler1. 26.2 target: NoiseChunk$1, the anonymous
// ContextProvider NoiseChunk used to fill one cell-corner column (its points were computed from the chunk's cell
// state; the mixin gave it ICoordinatesFilling for those points and forwarded the chunk's DfcObjectCache).
// 26.3: a set of sample points is a DensityVolume record (NoiseChunk's whole grid, InterpolatedFunction's cell-corner
// volume, the 2x2x2 volume of a single interpolated value); NoiseChunk has no inner class. The coordinate filling now
// lives on DensityVolume itself: x/y/z of every point in 26.3's index order (indexUnchecked: y fastest, then x, then
// z). MixinChunkNoiseSampler fills its preloaded arrays through it. The DfcObjectCache stays with the chunk
// (MixinChunkNoiseSampler): a volume belongs to no chunk.
import com.ishland.c2me.opts.dfc.common.ducks.ICoordinatesFilling;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(DensityVolume.class)
public abstract class MixinChunkNoiseSampler1 implements ICoordinatesFilling {
   @Shadow
   public abstract int sizeX();

   @Shadow
   public abstract int sizeY();

   @Shadow
   public abstract int sizeZ();

   @Shadow
   public abstract int blockX(int x);

   @Shadow
   public abstract int blockY(int y);

   @Shadow
   public abstract int blockZ(int z);

   @Override
   public void c2me$fillCoordinates(int[] x, int[] y, int[] z) {
      int index = 0;
      int sizeX = this.sizeX();
      int sizeY = this.sizeY();
      int sizeZ = this.sizeZ();
      for (int iz = 0; iz < sizeZ; iz++) {
         int blockZ = this.blockZ(iz);
         for (int ix = 0; ix < sizeX; ix++) {
            int blockX = this.blockX(ix);
            for (int iy = 0; iy < sizeY; iy++) {
               x[index] = blockX;
               y[index] = this.blockY(iy);
               z[index] = blockZ;
               index++;
            }
         }
      }
   }
}
