package main.walksy.lib.core.mixin.events;

import java.nio.file.InvalidPathException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import main.walksy.lib.api.event.WalksyLibEvents;
import main.walksy.lib.api.event.impl.FileDropEvent;
import main.walksy.lib.api.event.impl.MouseButtonInputEvent;
import main.walksy.lib.api.event.impl.MouseScrollInputEvent;
import main.walksy.lib.core.WalksyLib;
import net.minecraft.client.MouseHandler;
import net.minecraft.client.input.MouseButtonInfo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Task B source port of WalksyLib 2.0.7's MouseHandlerMixin for Minecraft 26.3.
 * 26.2 MouseHandler.onDrop(long, List<Path>, int failedCount); 26.3 is onDrop(long, List<String>).
 * The strings are turned into Paths here and the ones that are not valid paths are counted as failed,
 * which is what 26.2's failedCount reported. onButton and onScroll are unchanged.
 */
@Mixin(MouseHandler.class)
public class MouseHandlerMixin {
    @Inject(method = "onButton", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/platform/FramerateLimitTracker;onInputReceived()V"))
    public void onButton(long handle, MouseButtonInfo rawButtonInfo, int action, CallbackInfo ci) {
        WalksyLib.getInstance().getMouseHandler().onButton(rawButtonInfo.button(), action);
        WalksyLibEvents.MOUSE_BUTTON_INPUT.invoker().button(rawButtonInfo.button(), action, rawButtonInfo.modifiers());
    }

    @Inject(method = "onScroll", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/platform/FramerateLimitTracker;onInputReceived()V"))
    public void onScroll(long handle, double xoffset, double yoffset, CallbackInfo ci) {
        WalksyLibEvents.MOUSE_SCROLL_INPUT.invoker().scroll(xoffset, yoffset);
    }

    @Inject(method = "onDrop", at = @At("HEAD"))
    public void onDropFile(long handle, List<String> names, CallbackInfo ci) {
        List<Path> files = new ArrayList<>(names.size());
        int failedCount = 0;
        for (String name : names) {
            try {
                files.add(Path.of(name));
            } catch (InvalidPathException e) {
                failedCount++;
            }
        }
        WalksyLib.getInstance().onFileDrop(files);
        WalksyLibEvents.FILE_DROP.invoker().dropFile(files, failedCount);
    }
}
