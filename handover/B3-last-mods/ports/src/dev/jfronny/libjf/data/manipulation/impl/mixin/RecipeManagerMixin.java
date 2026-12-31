package dev.jfronny.libjf.data.manipulation.impl.mixin;

import dev.jfronny.libjf.LibJf;
import dev.jfronny.libjf.data.manipulation.api.RecipeUtil;
import java.util.function.Consumer;
import java.util.stream.Stream;
import net.minecraft.core.Holder;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeMap;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Task B2 source port of LibJF data-manipulation 26.2.2's RecipeManagerMixin for Minecraft 26.3.
 * 26.2: RecipeManager.prepare(ResourceManager, ProfilerFiller) scanned the recipe JSON into a SortedMap and fed
 *       every (id, recipe) through SortedMap.forEach into the new RecipeMap; LibJF redirected that forEach to drop
 *       recipes whose id is blocked (RecipeUtil.isIdBlocked).
 * 26.3: recipes are a registry; RecipeManager's constructor calls RecipeMap.create(HolderLookup), which feeds every
 *       Holder.Reference through listElements().forEach into the map. Same filter, on that loop, same log line.
 */
@Mixin(RecipeMap.class)
public class RecipeManagerMixin {
    @Redirect(method = "create", at = @At(value = "INVOKE", target = "Ljava/util/stream/Stream;forEach(Ljava/util/function/Consumer;)V", remap = false))
    private static void filterIterator(Stream<Holder.Reference<Recipe<?>>> instance, Consumer<Holder.Reference<Recipe<?>>> consumer) {
        instance.forEach(ref -> {
            Identifier id = ref.key().identifier();
            if (RecipeUtil.isIdBlocked(id)) {
                LibJf.LOGGER.info("Blocking recipe by identifier: " + id, new Object[0]);
            } else {
                consumer.accept(ref);
            }
        });
    }
}
