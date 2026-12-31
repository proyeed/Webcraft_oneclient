package com.natamus.collective.fabric.mixin;

import com.natamus.collective.fabric.callbacks.CollectiveFurnaceEvents;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.entity.AbstractFurnaceBlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Task B source port of Collective 8.67's AbstractFurnaceBlockEntityMixin for Minecraft 26.3.
 * 26.2: getBurnDuration(FuelValues, ItemStack), and the mixin asked FuelValues for the vanilla burn time at HEAD.
 * 26.3: getBurnDuration(ServerLevel, ItemStack) and FuelValues is gone (burn time comes from item components).
 * Same behaviour: take the vanilla burn time (now the method's own return value), pass it through Collective's
 * CALCULATE_FURNACE_BURN_TIME event and return the event's value when it differs.
 */
@Mixin(value = AbstractFurnaceBlockEntity.class, priority = 1001)
public class AbstractFurnaceBlockEntityMixin {
    @Inject(method = "getBurnDuration", at = @At("RETURN"), cancellable = true)
    public void AbstractFurnaceBlockEntity_getBurnDuration(ServerLevel level, ItemStack itemStack, CallbackInfoReturnable<Integer> ci) {
        if (!itemStack.isEmpty()) {
            int burntime = ci.getReturnValueI();
            int newburntime = CollectiveFurnaceEvents.CALCULATE_FURNACE_BURN_TIME.invoker().getFurnaceBurnTime(itemStack, burntime);
            if (burntime != newburntime) {
                ci.setReturnValue(newburntime);
            }
        }
    }
}
