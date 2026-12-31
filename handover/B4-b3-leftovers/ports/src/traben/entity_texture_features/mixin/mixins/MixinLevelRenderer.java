package traben.entity_texture_features.mixin.mixins;

import net.minecraft.client.renderer.LevelRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import traben.entity_texture_features.features.state.ETFState;

// Task B4 port to Webcraft's LevelRenderer: its submitEntities/submitBlockEntities walk the render-state lists by
// index (List.size() / List.get(int)) instead of an Iterator, so the per-element hook moves from Iterator.next() to
// List.get(int). Same check (the ETF state stack is empty before each entity or block entity, and at the end).
@Mixin(value = LevelRenderer.class, priority = 1010)
public class MixinLevelRenderer {
   @Inject(method = {"submitEntities", "submitBlockEntities"}, at = @At(value = "INVOKE", target = "Ljava/util/List;get(I)Ljava/lang/Object;"))
   private void emf$verify(CallbackInfo ci) {
      ETFState.stackVerifyEmpty();
   }

   @Inject(method = {"submitEntities", "submitBlockEntities"}, at = @At("TAIL"))
   private void emf$verifyEnd(CallbackInfo ci) {
      ETFState.stackVerifyEmpty();
   }
}
