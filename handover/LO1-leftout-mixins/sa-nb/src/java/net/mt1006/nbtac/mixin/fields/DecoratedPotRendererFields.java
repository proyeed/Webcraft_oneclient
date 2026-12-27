package net.mt1006.nbtac.mixin.fields;

import java.util.Optional;
import net.minecraft.client.renderer.blockentity.DecoratedPotRenderer;
import net.minecraft.world.item.ItemInstance;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

// 26.2: @Accessor static DECORATED_POT_SPRITES (Map<ResourceKey<Item>,SpriteId>, item -> pot pattern sprite).
// 26.3: that map is gone; the renderer resolves an item to its pot side sprite in getSideSprite(Optional<ItemInstance>)
// (PROVIDES_POTTERY_PATTERN -> DecoratedPotPattern.assetId -> Sheets.DECORATED_POT_MAPPER). This invoker exposes that lookup.
@Mixin(DecoratedPotRenderer.class)
public interface DecoratedPotRendererFields {
    @Invoker("getSideSprite")
    DecoratedPotRenderer.SideSprite invokeGetSideSprite(Optional<? extends ItemInstance> item);
}
