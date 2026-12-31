package net.mehvahdjukaar.polytone.mixins;

import com.llamalad7.mixinextras.sugar.Local;
import net.mehvahdjukaar.polytone.Polytone;
import net.minecraft.server.packs.PackLocationInfo;
import net.minecraft.server.packs.PackMetadataResources;
import net.minecraft.server.packs.PackResources;
import net.minecraft.server.packs.PackType;
import net.minecraft.server.packs.metadata.pack.PackFormat;
import net.minecraft.server.packs.repository.Pack;
import net.minecraft.server.packs.repository.Pack.Metadata;
import net.minecraft.server.packs.repository.Pack.ResourcesSupplier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Task B source port of Polytone 5.10.2's PackMixin for Minecraft 26.3.
 * 26.2 Pack.readPackMetadata opened the pack as PackResources; 26.3 opens it through
 * ResourcesSupplier.openMetadata, typed PackMetadataResources. The suppliers return the pack's own
 * PackResources (FilePackResources, PathPackResources), so the same object is handed to Polytone as before,
 * at the same point (just before the pack metadata section is read).
 */
@Mixin(Pack.class)
public class PackMixin {
    @Inject(
        method = "readPackMetadata",
        at = @At(
            value = "INVOKE",
            target = "Lnet/minecraft/server/packs/metadata/pack/PackMetadataSection;forPackType(Lnet/minecraft/server/packs/PackType;)Lnet/minecraft/server/packs/metadata/MetadataSectionType;",
            shift = Shift.BEFORE
        )
    )
    private static void polytone$onReadPackMetadata(
        PackLocationInfo packLocationInfo, ResourcesSupplier resourcesSupplier, PackFormat packFormat, PackType packType,
        CallbackInfoReturnable<Metadata> cir, @Local PackMetadataResources metadataResources
    ) {
        if (metadataResources instanceof PackResources packResources) {
            Polytone.CONFIGS.loadCurrentPackConfigs(packResources, packType);
        }
    }
}
