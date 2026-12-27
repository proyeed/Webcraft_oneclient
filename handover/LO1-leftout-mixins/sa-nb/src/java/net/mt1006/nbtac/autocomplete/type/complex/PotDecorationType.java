package net.mt1006.nbtac.autocomplete.type.complex;

import java.util.Objects;
import java.util.Optional;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.entity.BlockEntityTypes;
import net.mt1006.nbtac.autocomplete.SuggestionList;
import net.mt1006.nbtac.autocomplete.suggestions.IdSuggestion;
import net.mt1006.nbtac.autocomplete.type.PrimitiveType;
import net.mt1006.nbtac.autocomplete.type.Type;
import net.mt1006.nbtac.mixin.fields.DecoratedPotRendererFields;
import net.mt1006.nbtac.utils.RegistryUtils;

// 26.2 listed the keys of DecoratedPotRenderer.DECORATED_POT_SPRITES. 26.3 has no item-keyed map: the items that have a pot
// pattern sprite are the ones whose PROVIDES_POTTERY_PATTERN resolves, through the live renderer's getSideSprite, to a sprite
// other than the blank side. Read through the DecoratedPotRendererFields invoker on the dispatcher's DecoratedPotRenderer.
public class PotDecorationType extends ComplexType {
    public static final PotDecorationType INSTANCE = new PotDecorationType();

    private PotDecorationType() { super(PrimitiveType.STRING); }

    @Override
    public void getBasicSuggestions(Type.SuggestionListContext ctx, SuggestionList list) {
        list.add(new IdSuggestion(RegistryUtils.ITEM.getKey(Items.BRICK), "[#pot_decoration]", ctx.parserType(), 1, false));
        DecoratedPotRendererFields renderer = potRenderer();
        // Object, not SideSprite: SideSprite is package-private in 26.3, so this class only compares it through Object.equals.
        Object blank = renderer != null ? renderer.invokeGetSideSprite(Optional.empty()) : null;
        for (Item item : RegistryUtils.ITEM) {
            if (!item.components().has(DataComponents.PROVIDES_POTTERY_PATTERN)) { continue; }
            if (renderer != null) {
                Object sprite = renderer.invokeGetSideSprite(Optional.of(new ItemStack(item)));
                if (sprite == null || Objects.equals(sprite, blank)) { continue; }
            }
            // shortcut: before the block entity renderers are loaded (no renderer yet) the component alone decides, which is the
            // same set getSideSprite gives once they are; this keeps suggestions on screens opened before resource load ends.
            list.add(new IdSuggestion(RegistryUtils.ITEM.getKey(item), "[#pot_decoration]", ctx.parserType()));
        }
    }

    private static DecoratedPotRendererFields potRenderer() {
        Minecraft mc = Minecraft.getInstance();
        if (mc == null || mc.getBlockEntityRenderDispatcher() == null) { return null; }
        BlockEntityRenderState key = new BlockEntityRenderState();
        key.blockEntityType = BlockEntityTypes.DECORATED_POT;
        Object r = mc.getBlockEntityRenderDispatcher().getRenderer(key);
        return r instanceof DecoratedPotRendererFields f ? f : null;
    }
}
