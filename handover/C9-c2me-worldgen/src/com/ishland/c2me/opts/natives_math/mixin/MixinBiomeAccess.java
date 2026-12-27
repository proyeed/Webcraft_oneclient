package com.ishland.c2me.opts.natives_math.mixin;

// C9 port (26.2 -> 26.3): 26.3 BiomeManager.noiseBiomeSource is a BiomeResolver (26.2: BiomeManager.NoiseBiomeSource,
// same getNoiseBiome(III)). The zoom loop C2ME replaces with its native kernel moved in 26.3 from getBiome(BlockPos)
// into getBiome(int, int, int) (getBiome(BlockPos) now only delegates), so the overwrite is on getBiome(III): every
// caller of either form gets C2ME's native corner pick, as on 26.2. The kernel is C2ME's own
// c2me_natives_biome_access_sample (W3: bit-exact with 26.3's getFiddledDistance loop, 200,000 cases).
import com.ishland.c2me.opts.natives_math.common.Bindings;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeManager;
import net.minecraft.world.level.biome.BiomeResolver;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(BiomeManager.class)
public class MixinBiomeAccess {
   @Shadow @Final private long biomeZoomSeed;
   @Shadow @Final private BiomeResolver noiseBiomeSource;

   /**
    * @author ishland (C2ME), C9 26.3 port
    * @reason native biome zoom
    */
   @Overwrite
   public Holder<Biome> getBiome(int x, int y, int z) {
      int mask = Bindings.c2me_natives_biome_access_sample(this.biomeZoomSeed, x, y, z);
      return this.noiseBiomeSource.getNoiseBiome(
         (x - 2 >> 2) + ((mask & 4) != 0 ? 1 : 0),
         (y - 2 >> 2) + ((mask & 2) != 0 ? 1 : 0),
         (z - 2 >> 2) + ((mask & 1) != 0 ? 1 : 0)
      );
   }
}