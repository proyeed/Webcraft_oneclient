package jerozgen.languagereload.mixin;

import java.util.Map;
import jerozgen.languagereload.access.IAdvancementsTab;
import net.minecraft.advancements.AdvancementHolder;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.advancements.AdvancementTab;
import net.minecraft.client.gui.screens.advancements.AdvancementWidget;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

/**
 * Task B source port of Language Reload 1.7.8's AdvancementTabMixin for Minecraft 26.3.
 * 26.2 rebuilt each widget with new AdvancementWidget(tab, minecraft, node, display); 26.3 widgets no longer
 * hold their tab and are built with AdvancementWidget.createWidget(minecraft, node). Parent, children and
 * progress are copied over as before.
 */
@Mixin(AdvancementTab.class)
public abstract class AdvancementTabMixin implements IAdvancementsTab {
    @Shadow @Final private Minecraft minecraft;
    @Shadow @Final private Map<AdvancementHolder, AdvancementWidget> widgets;

    @Override
    public void languagereload_recreateWidgets() {
        this.widgets.replaceAll((advancement, widget) -> {
            AdvancementWidgetAccessor old = (AdvancementWidgetAccessor) widget;
            AdvancementWidget newWidget = AdvancementWidget.createWidget(this.minecraft, old.languagereload_getAdvancementNode());
            if (newWidget == null) return widget;
            newWidget.setProgress(old.languagereload_getProgress());
            ((AdvancementWidgetAccessor) newWidget).languagereload_setParent(old.languagereload_getParent());
            ((AdvancementWidgetAccessor) newWidget).languagereload_setChildren(old.languagereload_getChildren());
            return newWidget;
        });
    }
}
