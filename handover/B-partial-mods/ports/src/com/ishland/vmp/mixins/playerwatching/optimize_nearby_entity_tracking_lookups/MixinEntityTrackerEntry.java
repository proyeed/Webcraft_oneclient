package com.ishland.vmp.mixins.playerwatching.optimize_nearby_entity_tracking_lookups;

import com.ishland.vmp.common.playerwatching.EntityTrackerEntryExtension;
import net.minecraft.server.level.ServerEntity;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.UpdateInterval;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

/**
 * Task B source port of VMP 0.2.0+beta.7's MixinEntityTrackerEntry for Minecraft 26.3.
 * 26.2 ServerEntity.updateInterval was an int; 26.3 makes it an UpdateInterval. Vanilla 26.3 itself replaced
 * Mth.roundToward(tickCount, interval) with updateInterval.nextInterval(tickCount) and tickCount % interval == 0
 * with updateInterval.test(tickCount); this port makes the same two substitutions.
 */
@Mixin(ServerEntity.class)
public abstract class MixinEntityTrackerEntry implements EntityTrackerEntryExtension {
    @Shadow private int tickCount;
    @Shadow @Final private UpdateInterval updateInterval;
    @Shadow @Final private Entity entity;
    @Shadow private int teleportDelay;

    @Shadow public abstract void sendChanges();
    @Shadow protected abstract void sendDirtyEntityData();

    @Override
    public void vmp$tickAlways() {
        this.tickCount = this.updateInterval.nextInterval(this.tickCount);
        this.teleportDelay = 65536;
        this.entity.needsSync = true;
        this.sendChanges();
    }

    @Override
    public void vmp$syncEntityData() {
        this.tickCount++;
        if (this.updateInterval.test(this.tickCount)) {
            this.sendDirtyEntityData();
        }
    }
}
