package org.polyfrost.polydium.client.perf;

// Task C port of Polydium 1.4.25 TransformWrites (used by MixinTransformDirectWrite) for Webcraft (26.3).
// Polydium writes the per-draw Transform uniform straight into the mapped buffer instead of going through
// Std140Builder. 26.2's DynamicUniforms.Transform.write order was modelView, colorModulator, modelOffset,
// textureMatrix (offsets 0 / 64 / 80 / 96, 160 bytes). 26.3's DynamicGpuData.Transform.write (vanilla and Webcraft)
// writes modelView, textureMatrix, colorModulator, modelOffset through Std140Builder: offsets 0 / 64 / 128 / 144,
// ending at 156 (vec3 is 12 bytes, no trailing pad). Writing the 26.2 layout into the 26.3 block put the colour
// modulator where the shaders read the texture matrix, so every GUI draw came out invisible (the world draws its
// terrain through TerrainTransform and was unaffected). The direct write now uses the 26.3 layout and leaves the
// buffer position exactly where Std140Builder does.
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import org.joml.Matrix4fc;
import org.joml.Vector3fc;
import org.joml.Vector4fc;

public final class TransformWrites {
   public static final int SIZE = 156;

   private TransformWrites() {
   }

   public static boolean write(ByteBuffer buffer, Matrix4fc modelView, Vector4fc colorModulator, Vector3fc modelOffset, Matrix4fc textureMatrix) {
      int position = buffer.position();
      if (buffer.isDirect() && !buffer.isReadOnly() && buffer.order() == ByteOrder.nativeOrder() && buffer.limit() - position >= SIZE) {
         modelView.get(position, buffer);
         textureMatrix.get(position + 64, buffer);
         colorModulator.get(position + 128, buffer);
         modelOffset.get(position + 144, buffer);
         buffer.position(position + SIZE);
         return true;
      } else {
         return false;
      }
   }
}
