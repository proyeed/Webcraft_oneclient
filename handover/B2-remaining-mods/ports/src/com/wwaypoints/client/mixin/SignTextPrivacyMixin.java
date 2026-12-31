package com.wwaypoints.client.mixin;

import com.wwaypoints.client.SignTextPrivacy;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.block.entity.SignText;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Task B source port of wWaypoints 0.9.1's SignTextPrivacyMixin for Minecraft 26.3.
 * 26.2 had SignText.getMessage(int, boolean) and getMessages(boolean) returning Component[];
 * 26.3 only has getMessages(boolean) returning List<Component>. Same sanitising, on the list.
 */
@Mixin(SignText.class)
public class SignTextPrivacyMixin {
    @Inject(method = "getMessages", at = @At("RETURN"), cancellable = true)
    private void wwaypoints$protectMessages(boolean filtered, CallbackInfoReturnable<List<Component>> cir) {
        List<Component> original = cir.getReturnValue();
        if (original == null) return;
        List<Component> messages = null;
        for (int i = 0; i < original.size(); i++) {
            Component sanitized = SignTextPrivacy.sanitize(original.get(i));
            if (sanitized != original.get(i)) {
                if (messages == null) messages = new ArrayList<>(original);
                messages.set(i, sanitized);
            }
        }
        if (messages != null) cir.setReturnValue(messages);
    }
}
