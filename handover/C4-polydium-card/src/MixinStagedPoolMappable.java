package org.polyfrost.polydium.mixin.client.perf.vulkan;

// Task C4 port of Polydium 1.4.25 MixinStagedPoolMappable for Webcraft (26.3).
// Polydium makes the per-frame geometry buffers of StagedVertexBuffer's pools mappable (usage | MAP_WRITE for the
// vertex/index pools, usage 40 and 72) so that the frame's vertices can be written through a mapping, and creates
// them inside VmaPolicy.pooled. 26.3 decides how StagedVertexBuffer.uploadDrawsToBuffers fills those buffers from
// the device's own capability answer, DeviceInfo.features().persistentMapping(): with persistent mapping it writes
// through mappings, without it it uploads with CommandEncoder.writeToBuffer (and GpuBufferPool.endFrame reads the
// same answer; Webcraft's GlHeuristics sets it from GL_ARB_buffer_storage in the GL's extension set, and the answer
// is logged once below). A MAP_WRITE usage on a pool buffer turned PolyCompose's OneClient card black on Webcraft
// (task C3/C4 bisect: diag-b5 draws, diag-b8 with only this class off draws, b6/b7 black).
// So the mappable usage is added when the device reports persistent mapping, the same answer 26.3's own upload
// path reads; the pooled VMA scope is kept for every pool buffer as shipped.
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.renderpearl.api.buffers.GpuBuffer;
import com.mojang.renderpearl.api.device.GpuDevice;
import java.util.function.Supplier;
import org.polyfrost.polydium.client.perf.VmaPolicy;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(targets = "net.minecraft.client.renderer.StagedVertexBuffer$GpuBufferPool")
public abstract class MixinStagedPoolMappable {
   @org.spongepowered.asm.mixin.Unique
   private static boolean polydium$logged;

   @WrapOperation(
      method = "acquire",
      at = @At(
         value = "INVOKE",
         target = "Lcom/mojang/renderpearl/api/device/GpuDevice;createBuffer(Ljava/util/function/Supplier;IJ)Lcom/mojang/renderpearl/api/buffers/GpuBuffer;"
      )
   )
   private GpuBuffer polydium$createMappable(GpuDevice device, Supplier<String> label, int usage, long size, Operation<GpuBuffer> original) {
      boolean frameGeometry = usage == 40 || usage == 72;
      boolean persistent = device.getDeviceInfo().features().persistentMapping();
      if (!polydium$logged) {
         polydium$logged = true;
         org.slf4j.LoggerFactory.getLogger("polydium/perf").info("StagedPoolMappable: device persistentMapping={}", persistent);
      }
      if (frameGeometry && persistent) {
         usage |= 2;
      }

      int finalUsage = usage;
      return VmaPolicy.pooled(() -> (GpuBuffer)original.call(new Object[]{device, label, finalUsage, size}));
   }
}
