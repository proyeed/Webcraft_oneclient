package net.mehvahdjukaar.polytone.content.noise;

import com.google.gson.JsonElement;
import com.mojang.datafixers.util.Pair;
import com.mojang.serialization.Codec;
import com.mojang.serialization.Decoder;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import it.unimi.dsi.fastutil.ints.IntRBTreeSet;
import it.unimi.dsi.fastutil.ints.IntSortedSet;
import java.util.List;
import java.util.Map;
import java.util.Map.Entry;
import net.mehvahdjukaar.polytone.common.exp.ExpressionUtils;
import net.mehvahdjukaar.polytone.common.reloader.JsonPartialReloader;
import net.mehvahdjukaar.polytone.common.struc.MapRegistry;
import net.minecraft.core.HolderLookup.Provider;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.RegistryOps;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.WorldgenRandom;
import net.minecraft.world.level.levelgen.synth.SimplexNoise;

// Task B4 port to 26.3. The mod's noises were 26.2 PerlinSimplexNoise (octave sums of SimplexNoise), which 26.3
// removed. This class builds the same octave sum on 26.3 SimplexNoise, with 26.2's constructor logic (octave set,
// skipped octaves consume 262 randoms, positive octaves seeded from the zero octave) and 26.2's getValue(x, y,
// useNoiseOffsets). A noise is an Object[] {SimplexNoise[] withOffsets, SimplexNoise[] withoutOffsets, inputFactor,
// valueFactor}: 26.3's SimplexNoise always adds its random offsets inside get(), and 26.2's getValue(.., false) used
// the raw noise, so each octave is built twice from the same random sequence, once with offsets (new SimplexNoise(r))
// and once without (new SimplexNoise(r, true): 26.3 GradientNoise(r, 0.0) draws the same three doubles, scale 0).
// The other classes that held a PerlinSimplexNoise (ExpressionUtils and its noise functions, RandomProxy) are
// retyped to Object by spec and call getValue below. One difference that is 26.3's own: SimplexNoise.get returns a
// float (26.2 a double).
public class NoiseManager extends JsonPartialReloader {
   public static final Decoder<Object> NOISE_CODEC = RecordCodecBuilder.create(
      instance -> instance.group(Codec.INT.fieldOf("seed").forGetter(p -> 0), Codec.INT.listOf().fieldOf("octaves").forGetter(p -> List.of()))
         .apply(instance, (s, l) -> create(s.intValue(), l))
   );
   public static final Object DEFAULT = create(0L, List.of(1));
   private final MapRegistry<Object> noises = new MapRegistry<>("Polytone Simplex Noises");

   public NoiseManager() {
      super("noises");
   }

   private static Object create(long seed, List<Integer> octaves) {
      long[] positiveSeed = new long[1];
      SimplexNoise[] withOffsets = levels(RandomSource.create(seed), octaves, true, positiveSeed);
      SimplexNoise[] withoutOffsets = levels(RandomSource.create(seed), octaves, false, positiveSeed);
      IntSortedSet set = new IntRBTreeSet(octaves);
      int high = set.lastInt();
      int count = -set.firstInt() + high + 1;
      return new Object[]{withOffsets, withoutOffsets, Math.pow(2.0, high), 1.0 / (Math.pow(2.0, count) - 1.0)};
   }

   // 26.2 PerlinSimplexNoise(RandomSource, IntSortedSet). The positive octaves' seed comes from the zero octave's value
   // at its own offsets: the with-offsets pass computes it into positiveSeed[0] and the raw pass reuses it.
   private static SimplexNoise[] levels(RandomSource random, List<Integer> octaveList, boolean offsets, long[] positiveSeed) {
      IntSortedSet octaveSet = new IntRBTreeSet(octaveList);
      if (octaveSet.isEmpty()) {
         throw new IllegalArgumentException("Need some octaves!");
      }
      int low = -octaveSet.firstInt();
      int high = octaveSet.lastInt();
      int count = low + high + 1;
      if (count < 1) {
         throw new IllegalArgumentException("Total number of octaves needs to be >= 1");
      }
      SimplexNoise zero = offsets ? new SimplexNoise(random) : new SimplexNoise(random, true);
      SimplexNoise[] levels = new SimplexNoise[count];
      if (high >= 0 && high < count && octaveSet.contains(0)) {
         levels[high] = zero;
      }
      for (int i = high + 1; i < count; i++) {
         if (i >= 0 && octaveSet.contains(high - i)) {
            levels[i] = offsets ? new SimplexNoise(random) : new SimplexNoise(random, true);
         } else {
            random.consumeCount(262);
         }
      }
      if (high > 0) {
         // 26.2: zero.getValue(zero.xo, zero.yo, zero.zo); 26.3's offset noise at (0, 0, 0) is that same point
         if (offsets) {
            positiveSeed[0] = (long)((double)zero.get(0.0, 0.0, 0.0) * 9.223372E18F);
         }
         RandomSource positive = new WorldgenRandom(new LegacyRandomSource(positiveSeed[0]));
         for (int i = high - 1; i >= 0; i--) {
            if (i < count && octaveSet.contains(high - i)) {
               levels[i] = offsets ? new SimplexNoise(positive) : new SimplexNoise(positive, true);
            } else {
               positive.consumeCount(262);
            }
         }
      }
      return levels;
   }

   // 26.2 PerlinSimplexNoise.getValue(x, y, useNoiseOffsets)
   public static double getValue(Object noise, double x, double y, boolean useNoiseOffsets) {
      Object[] n = (Object[])noise;
      SimplexNoise[] levels = (SimplexNoise[])(useNoiseOffsets ? n[0] : n[1]);
      double factor = (Double)n[2];
      double valueFactor = (Double)n[3];
      double value = 0.0;
      for (SimplexNoise level : levels) {
         if (level != null) {
            value += level.get(x * factor, y * factor) * valueFactor;
         }
         factor /= 2.0;
         valueFactor *= 2.0;
      }
      return value;
   }

   public Object getNoise(String id) {
      return this.noises.getValue(id);
   }

   @Override
   protected void resetWithLevel(boolean logOff) {
      this.noises.clear();
   }

   protected void parseWithLevel(Map<Identifier, JsonElement> jsons, RegistryOps<JsonElement> ops, Provider access) {
      for (Entry<Identifier, JsonElement> e : jsons.entrySet()) {
         Identifier id = e.getKey();
         JsonElement json = e.getValue();
         Object noise = ((Pair<Object, JsonElement>)NOISE_CODEC.decode(ops, json)
               .getOrThrow(errorMsg -> new IllegalStateException("Could not decode Noise with json id " + id + "\n error: " + errorMsg)))
            .getFirst();
         this.noises.register(id, noise);
      }

      ExpressionUtils.regenNoiseFunctions((java.util.Set)this.noises.getEntries());
   }

   @Override
   protected void applyWithLevel(Provider access, boolean isLogIn) {
   }
}
