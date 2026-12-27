package org.polyfrost.polydium.client.perf;

// Task C10 port of Polydium 1.4.25 GlSubData for Webcraft (26.3), on top of C2's port.
// 26.2: write() uploads with the buffer's own DirectStateAccess: dsa.bufferSubData(handle, offset, src, usage).
// Webcraft's engine does not hand mods that DSA object (C2: field compiled out, the accessor answers null). C2 then
// rebuilt 26.3's DirectStateAccess$Emulated sequence from mod code (bind handle, glBufferSubData, unbind), but in
// Webcraft every one of those writes fails with WebGL "INVALID_OPERATION: bufferSubData: no buffer" (248-252 per run in
// every 140-jar, halfB and qB1 log, 0 in sets where Polydium does not run): the bind from mod code leaves no WebGL buffer
// on the target. Those writes include Polydium's level projection ring (MixinLevelProjectionRing -> UniformRing.write),
// so the world projection UBO is never filled and nothing of the world draws (sky-only frame).
// When the DSA object is not reachable, this port hands the same upload to the engine itself, so no GL handle or DSA
// is read from mod code: a MAP_WRITE buffer (the uniform rings) is written through GpuBufferSlice.map(false, true),
// the path Polydium's own UniformRing.write takes for non-direct buffers; any other buffer through 26.3's
// CommandEncoder.writeToBuffer(slice, src), which on GL is device.directStateAccess().bufferSubData(handle, offset,
// src, usage), the call Polydium makes on desktop. Same buffer, same offset, same bytes.
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.renderpearl.api.buffers.GpuBuffer;
import com.mojang.renderpearl.api.buffers.GpuBufferSlice;
import com.mojang.renderpearl.backend.opengl.DirectStateAccess;
import com.mojang.renderpearl.backend.opengl.GlBuffer;
import java.nio.ByteBuffer;
import org.polyfrost.polydium.mixin.client.perf.GlBufferAccessor;
import org.polyfrost.polydium.mixin.client.perf.GlBufferDirectAccessor;

public final class GlSubData {
   private GlSubData() {
   }

   public static boolean applies(GpuBuffer buffer) {
      return buffer instanceof GlBuffer.Direct && !buffer.isClosed() && !((GlBufferAccessor)buffer).polydium$canPersistentMap();
   }

   public static void write(GpuBuffer buffer, long offset, ByteBuffer src) {
      GlBuffer gl = (GlBuffer)buffer;
      DirectStateAccess dsa = ((GlBufferDirectAccessor)gl).polydium$dsa();
      if (dsa != null) {
         dsa.bufferSubData(gl.handle(), offset, src, gl.usage());
         return;
      }
      int n = src.remaining();
      GpuBufferSlice slice = buffer.slice(offset, (long)n);
      GpuBufferSlice.MappedView view;
      try {
         // Polydium's own fallback in UniformRing.write: map the range for writing and copy the bytes in. The engine
         // uploads the range on unmap with its own handle (Webcraft's shadow-mapped GL buffers).
         view = slice.map(false, true);
      } catch (IllegalStateException notWritable) {
         // GlBuffer$Direct.map refuses a buffer without MAP_WRITE before it touches any state ("Buffer is not
         // writable"). The usage bits are left to the engine's own check because mod code cannot rely on reading the
         // engine's buffer fields. Such buffers (staged vertex pool) take 26.3's upload command, run by the engine.
         RenderSystem.getDevice().createCommandEncoder().writeToBuffer(slice, src);
         return;
      }
      try {
         view.data().put(0, src, src.position(), n);
      } finally {
         view.close();
      }
   }
}
