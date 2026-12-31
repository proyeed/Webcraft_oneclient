package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinRenderTypeEquality for Webcraft (26.3).
// 26.2 RenderTypeFeatureRenderer$Group.getOrAddDraw found an existing draw with drawRenderTypes.indexOf(prepared)
// (record equality); Polydium replaced that indexOf with its structural equality (RenderTypeEquality.same: pipeline,
// scissor, dynamic transforms, output target, textures) plus a hash index once the list has more than 8 entries.
// Webcraft's port of getOrAddDraw has no indexOf: it keeps an IdentityHashMap per RenderType and otherwise scans
// drawRenderTypes calling its own static samePrepared(a, b) (name, pipeline, OIT pipeline set, transforms, scissor,
// textures). Handler 1 now wraps that comparison with Polydium's equality: two prepared types are merged only when
// both Polydium's and Webcraft's checks agree (Webcraft's OIT/name check must stay, or translucent OIT draws merge).
// Webcraft's engine has no fastutil Object2IntOpenCustomHashMap; the index uses Object2IntLinkedOpenCustomHashMap (same API).
// Handler 2 (index maintenance on drawRenderTypes.add, ordinal 1) fits Webcraft's body unchanged.
// shortcut: the hash index is kept up to date but Webcraft's scan does not consult it (its IdentityHashMap already
// short-cuts repeated RenderTypes); upgrade by wrapping the scan if profiling shows long drawRenderTypes lists.
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import it.unimi.dsi.fastutil.objects.Object2IntLinkedOpenCustomHashMap;
import java.util.List;
import net.minecraft.client.renderer.rendertype.PreparedRenderType;
import org.polyfrost.polydium.client.perf.RenderTypeEquality;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(targets = "net.minecraft.client.renderer.feature.RenderTypeFeatureRenderer$Group")
public class MixinRenderTypeEquality {
   @Unique
   private static final int POLYDIUM_LINEAR_SEARCH_LIMIT = 8;
   @Unique
   private Object2IntLinkedOpenCustomHashMap<PreparedRenderType> polydium$index;

   @WrapOperation(
      method = "getOrAddDraw",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/feature/RenderTypeFeatureRenderer$Group;samePrepared(Lnet/minecraft/client/renderer/rendertype/PreparedRenderType;Lnet/minecraft/client/renderer/rendertype/PreparedRenderType;)Z"
      )
   )
   private static boolean polydium$indexOfPrepared(PreparedRenderType wanted, PreparedRenderType other, Operation<Boolean> original) {
      if (wanted == other) {
         return true;
      }
      return RenderTypeEquality.same(wanted, other) && (Boolean)original.call(new Object[]{wanted, other});
   }

   @WrapOperation(method = "getOrAddDraw", at = @At(value = "INVOKE", target = "Ljava/util/List;add(Ljava/lang/Object;)Z", ordinal = 1))
   private boolean polydium$indexAdded(List<Object> list, Object value, Operation<Boolean> original) {
      boolean added = (Boolean)original.call(new Object[]{list, value});
      Object2IntLinkedOpenCustomHashMap<PreparedRenderType> index = this.polydium$index;
      if (index != null) {
         if (value instanceof PreparedRenderType type) {
            index.putIfAbsent(type, list.size() - 1);
         }
         return added;
      } else {
         if (list.size() > 8) {
            index = new Object2IntLinkedOpenCustomHashMap<>(list.size() * 2, RenderTypeEquality.STRATEGY);
            index.defaultReturnValue(-1);
            int position = 0;
            for (int size = list.size(); position < size; position++) {
               if (list.get(position) instanceof PreparedRenderType type) {
                  index.putIfAbsent(type, position);
               }
            }
            this.polydium$index = index;
         }
         return added;
      }
   }
}
