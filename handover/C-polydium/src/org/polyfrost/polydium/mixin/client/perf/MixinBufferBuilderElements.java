package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinBufferBuilderElements for Webcraft (26.3).
// 26.2 BufferBuilder.<init> looped over BufferBuilder.elementNames calling format.getElement(name) for every new
// builder; Polydium cached the resolved elements per VertexFormat (field added by MixinBufferBuilderElementsFormat)
// and answered getElement from that cache. Webcraft moved that loop into BufferBuilder$FormatInfo.<init>(VertexFormat)
// (FormatInfo objects are themselves cached per format in BufferBuilder.formatInfo), so the same element cache now
// wraps the getElement call there. `index` is the loop counter (int local ordinal 1, as in 26.2).
// The cache lives on the VertexFormat through BufferBuilderElements when that interface is on the class; when the
// format class was defined before Webcraft armed the mixins (so the interface is missing) it falls back to an
// identity map keyed by the format, which keeps the same per-format cache.
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.renderpearl.api.vertex.VertexFormat;
import com.mojang.renderpearl.api.vertex.VertexFormatElement;
import java.util.IdentityHashMap;
import java.util.Map;
import org.polyfrost.polydium.client.perf.BufferBuilderElements;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(targets = "com.mojang.blaze3d.vertex.BufferBuilder$FormatInfo")
public class MixinBufferBuilderElements {
   @Unique
   private static final Map<VertexFormat, VertexFormatElement[]> polydium$byFormat = new IdentityHashMap<>();

   @WrapOperation(
      method = "<init>",
      at = @At(
         value = "INVOKE",
         target = "Lcom/mojang/renderpearl/api/vertex/VertexFormat;getElement(Ljava/lang/String;)Lcom/mojang/renderpearl/api/vertex/VertexFormatElement;"
      )
   )
   private VertexFormatElement polydium$cachedElement(VertexFormat format, String name, Operation<VertexFormatElement> original, @Local(ordinal = 1) int index) {
      if (index < 0) {
         return (VertexFormatElement)original.call(new Object[]{format, name});
      }
      Object self = format;
      VertexFormatElement[] elements = self instanceof BufferBuilderElements holder ? holder.polydium$getBufferElements() : polydium$byFormat.get(format);
      if (elements == null || index >= elements.length) {
         VertexFormatElement[] grown = new VertexFormatElement[index + 1];
         if (elements != null) System.arraycopy(elements, 0, grown, 0, elements.length);
         elements = grown;
         if (self instanceof BufferBuilderElements holder) holder.polydium$setBufferElements(elements);
         else polydium$byFormat.put(format, elements);
      }
      VertexFormatElement element = elements[index];
      if (element == null) {
         element = (VertexFormatElement)original.call(new Object[]{format, name});
         elements[index] = element;
      }
      return element;
   }
}
