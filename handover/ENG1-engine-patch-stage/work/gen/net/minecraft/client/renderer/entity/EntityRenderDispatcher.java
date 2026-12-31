package net.minecraft.client.renderer.entity;

import com.google.common.collect.ImmutableMap;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.Map;
import java.util.function.Supplier;
import net.minecraft.CrashReport;
import net.minecraft.CrashReportCategory;
import net.minecraft.ReportedException;
import net.minecraft.client.Camera;
import net.minecraft.client.Options;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.entity.ClientMannequin;
import net.minecraft.client.gui.Font;
import net.minecraft.client.model.geom.EntityModelSet;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.MapRenderer;
import net.minecraft.client.renderer.PlayerSkinRenderCache;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.block.BlockModelResolver;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRendererProvider.Context;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.TextureManager;
import net.minecraft.client.resources.model.EquipmentAssetManager;
import net.minecraft.client.resources.model.sprite.AtlasManager;
import net.minecraft.client.resources.palette.PalettedTextureManager;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.PlayerModelType;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.jspecify.annotations.Nullable;

public class EntityRenderDispatcher implements ResourceManagerReloadListener {
   private Map<EntityType<?>, EntityRenderer<?, ?>> renderers = ImmutableMap.of();
   private Map<PlayerModelType, AvatarRenderer<AbstractClientPlayer>> playerRenderers = Map.of();
   private Map<PlayerModelType, AvatarRenderer<ClientMannequin>> mannequinRenderers = Map.of();
   public final TextureManager textureManager;
   public @Nullable Camera camera;
   public Entity crosshairPickEntity;
   private final BlockModelResolver blockModelResolver;
   private final ItemModelResolver itemModelResolver;
   private final MapRenderer mapRenderer;
   private final AtlasManager atlasManager;
   private final Font font;
   public final Options options;
   private final Supplier<EntityModelSet> entityModels;
   private final EquipmentAssetManager equipmentAssets;
   private final PlayerSkinRenderCache playerSkinRenderCache;
   private final PalettedTextureManager palettedTextures;

   public <E extends Entity> int getPackedLightCoords(final E entity, final float partialTickTime) {
      return this.getRenderer(entity).getPackedLightCoords(entity, partialTickTime);
   }

   public EntityRenderDispatcher(
      final TextureManager textureManager,
      final BlockModelResolver blockModelResolver,
      final ItemModelResolver itemModelResolver,
      final MapRenderer mapRenderer,
      final AtlasManager atlasManager,
      final Font font,
      final Options options,
      final Supplier<EntityModelSet> entityModels,
      final EquipmentAssetManager equipmentAssets,
      final PlayerSkinRenderCache playerSkinRenderCache,
      final PalettedTextureManager palettedTextures
   ) {
      this.textureManager = textureManager;
      this.blockModelResolver = blockModelResolver;
      this.itemModelResolver = itemModelResolver;
      this.mapRenderer = mapRenderer;
      this.atlasManager = atlasManager;
      this.playerSkinRenderCache = playerSkinRenderCache;
      this.font = font;
      this.options = options;
      this.entityModels = entityModels;
      this.equipmentAssets = equipmentAssets;
      this.palettedTextures = palettedTextures;
   }

   private static final boolean WEB263_LAZY = "true".equals(System.getProperty("web263.lazyModels"));
   public static boolean web263SkipBlobShadows;
   private @Nullable ResourceManager web263DeferredManager;

   public void web263EnsureLoaded() {
      ResourceManager manager = this.web263DeferredManager;
      if (manager != null) {
         this.web263DeferredManager = null;
         this.web263LoadRenderers(manager);
      }
   }

   public void web263Cancel() {
      this.web263DeferredManager = null;
   }
   public static java.util.function.@Nullable BiConsumer<Context, Map<net.minecraft.world.entity.EntityType<?>, EntityRenderer<?, ?>>> webDynamicEntityRenderersHook;
   private @Nullable Context web263LastContext;

   private @Nullable EntityRenderer<?, ?> web263GetOrRefreshRenderer(final net.minecraft.world.entity.EntityType<?> type) {
      EntityRenderer<?, ?> r = this.renderers.get(type);
      if (r == null && webDynamicEntityRenderersHook != null && this.web263LastContext != null) {
         Map<net.minecraft.world.entity.EntityType<?>, EntityRenderer<?, ?>> mutable = this.renderers;
         if (mutable instanceof ImmutableMap) {
            mutable = new java.util.HashMap<>(mutable);
         }
         webDynamicEntityRenderersHook.accept(this.web263LastContext, mutable);
         this.renderers = mutable;
         r = this.renderers.get(type);
      }
      return r;
   }

   public <T extends Entity> EntityRenderer<? super T, ?> getRenderer(final T entity) {
      if (this.web263DeferredManager != null) {
         this.web263EnsureLoaded();
      }
      return (EntityRenderer<? super T, ?>)(switch (entity) {
         case AbstractClientPlayer player -> (EntityRenderer)this.getAvatarRenderer(this.playerRenderers, player);
         case ClientMannequin mannequin -> (EntityRenderer)this.getAvatarRenderer(this.mannequinRenderers, mannequin);
        default -> (EntityRenderer)this.web263GetOrRefreshRenderer(entity.getType());
      });
   }

   private <T extends Avatar & ClientAvatarEntity> AvatarRenderer<T> getAvatarRenderer(final Map<PlayerModelType, AvatarRenderer<T>> renderers, final T entity) {
      PlayerModelType model = entity.getSkin().model();
      AvatarRenderer<T> playerRenderer = renderers.get(model);
      return playerRenderer != null ? playerRenderer : renderers.get(PlayerModelType.WIDE);
   }

   public AvatarRenderer<?> getRenderer(final AvatarRenderState state) {
      if (this.web263DeferredManager != null) {
         this.web263EnsureLoaded();
      }
      AvatarRenderer<AbstractClientPlayer> playerRenderer = this.playerRenderers.get(state.skin.model());
      return playerRenderer != null ? playerRenderer : this.playerRenderers.get(PlayerModelType.WIDE);
   }

   public <S extends EntityRenderState> EntityRenderer<?, ? super S> getRenderer(final S entityRenderState) {
      if (this.web263DeferredManager != null) {
         this.web263EnsureLoaded();
      }
      return (EntityRenderer<?, ? super S>)(entityRenderState instanceof AvatarRenderState avatarRenderState
         ? this.getRenderer(avatarRenderState)
        : (EntityRenderer)this.web263GetOrRefreshRenderer(entityRenderState.entityType));
   }

   public void prepare(final Camera camera, final Entity crosshairPickEntity) {
      this.camera = camera;
      this.crosshairPickEntity = crosshairPickEntity;
   }

   public <E extends Entity> boolean shouldRender(
      final E entity, final Frustum culler, final double camX, final double camY, final double camZ, final float partialTicks
   ) {
      EntityRenderer<? super E, ?> renderer = this.getRenderer(entity);
      return renderer.shouldRender(entity, culler, camX, camY, camZ, partialTicks);
   }

   public <E extends Entity> net.minecraft.world.phys.AABB getBoundingBoxForCulling(final E entity, final float partialTicks) {
      return this.getRenderer(entity).getBoundingBoxForCulling(entity, partialTicks);
   }

   public <E extends Entity> EntityRenderState extractEntity(final E entity, final float partialTicks) {
      EntityRenderer<? super E, ?> renderer = this.getRenderer(entity);

      try {
         return renderer.createRenderState(entity, partialTicks);
      } catch (Throwable var8) {
         CrashReport report = CrashReport.forThrowable(var8, "Extracting render state for an entity in world");
         CrashReportCategory entityCat = report.addCategory("Entity being extracted");
         entity.fillCrashReportCategory(entityCat);
         CrashReportCategory rendererCategory = this.fillRendererDetails(renderer, report);
         rendererCategory.setDetail("Delta", partialTicks);
         throw new ReportedException(report);
      }
   }

   public <S extends EntityRenderState> void submit(
      final S renderState,
      final CameraRenderState camera,
      final double x,
      final double y,
      final double z,
      final PoseStack poseStack,
      final SubmitNodeCollector submitNodeCollector
   ) {
      EntityRenderer<?, ? super S> renderer = this.getRenderer(renderState);

      try {
         Vec3 pos = renderer.getRenderOffset(renderState);
         double relativeX = x + pos.x();
         double relativeY = y + pos.y();
         double relativeZ = z + pos.z();
         poseStack.pushPose();
         poseStack.translate(relativeX, relativeY, relativeZ);
         renderer.submit(renderState, poseStack, submitNodeCollector, camera);
         if (renderState.displayFireAnimation) {
            submitNodeCollector.submitFlame(poseStack, renderState, Mth.rotationAroundAxis(Mth.Y_AXIS, camera.orientation, new Quaternionf()));
         }

         if (renderState instanceof AvatarRenderState) {
            poseStack.translate(-pos.x(), -pos.y(), -pos.z());
         }

         if (!web263SkipBlobShadows && !renderState.shadowPieces.isEmpty()) {
            submitNodeCollector.submitShadow(poseStack, renderState.shadowRadius, renderState.shadowPieces);
         }

         if (!(renderState instanceof AvatarRenderState)) {
            poseStack.translate(-pos.x(), -pos.y(), -pos.z());
         }

         poseStack.popPose();
      } catch (Throwable var19) {
         CrashReport report = CrashReport.forThrowable(var19, "Rendering entity in world");
         CrashReportCategory entityCat = report.addCategory("EntityRenderState being rendered");
         renderState.fillCrashReportCategory(entityCat);
         this.fillRendererDetails(renderer, report);
         throw new ReportedException(report);
      }
   }

   private <S extends EntityRenderState> CrashReportCategory fillRendererDetails(final EntityRenderer<?, S> renderer, final CrashReport report) {
      CrashReportCategory category = report.addCategory("Renderer details");
      category.setDetail("Assigned renderer", renderer);
      return category;
   }

   public void resetCamera() {
      this.camera = null;
      this.crosshairPickEntity = null;
   }

   public double distanceToSqr(final Entity entity) {
      return this.camera.position().distanceToSqr(entity.position());
   }

   @Override
   public void onResourceManagerReload(final ResourceManager resourceManager) {
      if (WEB263_LAZY && this.renderers.isEmpty() && this.web263DeferredManager == null) {
         this.web263DeferredManager = resourceManager;
         return;
      }
      this.web263DeferredManager = null;
      this.web263LoadRenderers(resourceManager);
   }

   private void web263LoadRenderers(final ResourceManager resourceManager) {
      Context context = new Context(
         this,
         this.blockModelResolver,
         this.itemModelResolver,
         this.mapRenderer,
         resourceManager,
         this.entityModels.get(),
         this.equipmentAssets,
         this.atlasManager,
         this.font,
         this.playerSkinRenderCache,
         this.palettedTextures
      );
      this.web263LastContext = context;
      // FB3: keep the map createEntityRenderers returns (e.g. ModernFix's lazy EntityRendererMap, which its setRendererField
      // redirect stores); only Mojang's ImmutableMap is copied so webDynamicEntityRenderersHook can add to it.
      Map<net.minecraft.world.entity.EntityType<?>, EntityRenderer<?, ?>> loaded = EntityRenderers.createEntityRenderers(context);
      if (loaded instanceof ImmutableMap) {
         loaded = new java.util.HashMap<>(loaded);
      }
      if (webDynamicEntityRenderersHook != null) {
         webDynamicEntityRenderersHook.accept(context, loaded);
      }
      this.renderers = loaded;
      this.playerRenderers = EntityRenderers.createAvatarRenderers(context);
      this.mannequinRenderers = EntityRenderers.createAvatarRenderers(context);
   }
}
