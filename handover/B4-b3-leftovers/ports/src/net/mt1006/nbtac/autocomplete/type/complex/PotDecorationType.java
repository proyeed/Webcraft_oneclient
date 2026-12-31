package net.mt1006.nbtac.autocomplete.type.complex;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.mt1006.nbtac.autocomplete.SuggestionList;
import net.mt1006.nbtac.autocomplete.suggestions.IdSuggestion;
import net.mt1006.nbtac.autocomplete.type.PrimitiveType;
import net.mt1006.nbtac.autocomplete.type.Type;
import net.mt1006.nbtac.utils.RegistryUtils;

/**
 * Task B source port of NBTac 2.1's PotDecorationType for Minecraft 26.3.
 * 26.2 listed the keys of DecoratedPotRenderer's item-to-sprite map (read through an accessor). 26.3 has no such
 * map: an item decorates a pot when it carries the PROVIDES_POTTERY_PATTERN component. Same suggestions, from that.
 */
public class PotDecorationType extends ComplexType {
    public static final PotDecorationType INSTANCE = new PotDecorationType();

    private PotDecorationType() {
        super(PrimitiveType.STRING);
    }

    @Override
    public void getBasicSuggestions(Type.SuggestionListContext ctx, SuggestionList list) {
        list.add(new IdSuggestion(RegistryUtils.ITEM.getKey(Items.BRICK), "[#pot_decoration]", ctx.parserType(), 1, false));
        for (Item item : RegistryUtils.ITEM) {
            if (item.components().has(DataComponents.PROVIDES_POTTERY_PATTERN)) {
                list.add(new IdSuggestion(RegistryUtils.ITEM.getKey(item), "[#pot_decoration]", ctx.parserType()));
            }
        }
    }
}
