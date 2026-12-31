package com.ishland.c2me.opts.worldgen.vanilla.mixin.structure_weight_sampler;

// W port (26.2 -> 26.3) of C2ME opts-worldgen-vanilla structure_weight_sampler.
// 26.2: Beardifier.compute(FunctionContext) iterated List<Rigid> and List<JigsawJunction> (an Iterator per call, per
// block); C2ME overwrote it to iterate arrays made once from those lists, and inlined the bury contribution.
// 26.3: Beardifier is a DensitySampler; the per-block work is sampleValueUnchecked(int, int, int) (called by
// sampleValue and by Webcraft's non-SIMD volume path), still iterating the two Lists, now in float. This port keeps
// 26.3's float arithmetic exactly (same terms, same order, 26.3's getBuryContribution/getBeardContribution) and applies
// C2ME's change: the pieces and junctions are iterated as arrays cached on first use instead of through iterators.
import java.util.List;
import net.minecraft.world.level.levelgen.Beardifier;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.TerrainAdjustment;
import net.minecraft.world.level.levelgen.structure.pools.JigsawJunction;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;

@Mixin(Beardifier.class)
public abstract class MixinStructureWeightSampler {
   @Shadow
   @Final
   private List<Beardifier.Rigid> pieces;
   @Shadow
   @Final
   private List<JigsawJunction> junctions;
   @Unique
   private Beardifier.Rigid[] c2me$pieceArray;
   @Unique
   private JigsawJunction[] c2me$junctionArray;

   @Shadow
   private static float getBuryContribution(float dx, float dy, float dz) {
      throw new AbstractMethodError();
   }

   @Shadow
   private static float getBeardContribution(int dx, int dy, int dz, int yToGround) {
      throw new AbstractMethodError();
   }

   /** @author ishland (C2ME), ported to 26.3 by Webcraft task W @reason iterate cached arrays instead of List iterators */
   @Overwrite
   private float sampleValueUnchecked(final int blockX, final int blockY, final int blockZ) {
      Beardifier.Rigid[] rigids = this.c2me$pieceArray;
      JigsawJunction[] junctionArray = this.c2me$junctionArray;
      if (rigids == null || junctionArray == null) {
         this.c2me$pieceArray = rigids = this.pieces.toArray(Beardifier.Rigid[]::new);
         this.c2me$junctionArray = junctionArray = this.junctions.toArray(JigsawJunction[]::new);
      }
      float noiseValue = 0.0F;
      for (Beardifier.Rigid rigid : rigids) {
         BoundingBox box = rigid.box();
         int groundLevelDelta = rigid.groundLevelDelta();
         int dx = Math.max(0, Math.max(box.minX() - blockX, blockX - box.maxX()));
         int dz = Math.max(0, Math.max(box.minZ() - blockZ, blockZ - box.maxZ()));
         int groundY = box.minY() + groundLevelDelta;
         int dyToGround = blockY - groundY;
         // if/else instead of 26.3's enum switch: an enum switch compiles to a synthetic $SwitchMap class the jar lacks
         TerrainAdjustment adjustment = rigid.terrainAdjustment();
         if (adjustment == TerrainAdjustment.BURY) {
            noiseValue += getBuryContribution(dx, dyToGround / 2.0F, dz);
         } else if (adjustment == TerrainAdjustment.BEARD_THIN) {
            noiseValue += getBeardContribution(dx, dyToGround, dz, dyToGround) * 0.8F;
         } else if (adjustment == TerrainAdjustment.BEARD_BOX) {
            int dy = Math.max(0, Math.max(groundY - blockY, blockY - box.maxY()));
            noiseValue += getBeardContribution(dx, dy, dz, dyToGround) * 0.8F;
         } else if (adjustment == TerrainAdjustment.ENCAPSULATE) {
            int dy = Math.max(0, Math.max(box.minY() - blockY, blockY - box.maxY()));
            noiseValue += getBuryContribution(dx / 2.0F, dy / 2.0F, dz / 2.0F) * 0.8F;
         } else {
            noiseValue += 0.0F;
         }
      }
      for (JigsawJunction junction : junctionArray) {
         int dx = blockX - junction.getSourceX();
         int dy = blockY - junction.getSourceGroundY();
         int dz = blockZ - junction.getSourceZ();
         noiseValue += getBeardContribution(dx, dy, dz, dy) * 0.4F;
      }
      return noiseValue;
   }
}
