package dev.kirant.cwb;

import com.mojang.blaze3d.platform.Window;
import dev.kirant.cwb.util.MinecraftWindow;
import dev.kirant.cwb.util.OS;
import org.lwjgl.sdl.SDLHints;
import org.lwjgl.sdl.SDLVideo;

/**
 * Task B5 port of Cubes Without Borders' window hints to 26.3 (SDL). 26.2 set GLFW window attributes
 * (GLFW_RESIZABLE 0x20003, GLFW_DECORATED 0x20005, GLFW_AUTO_ICONIFY 0x20006) and restored with glfwFocusWindow +
 * glfwRestoreWindow. The SDL counterparts: SDL_SetWindowResizable, SDL_SetWindowBordered, the
 * SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS hint, and SDL_RaiseWindow + SDL_RestoreWindow. In Webcraft these go to its SDL layer
 * (recipe b5-cwb-screens): raising focuses the page; borders, resizing and minimising belong to the browser window,
 * which a page cannot change, so those calls are recorded and succeed without effect.
 */
public final class WindowHints {
   private static final WindowHint MACOS_RESIZABLE = OS.isMacOS() ? MinecraftWindow.MacOS::setResizable : (w, v) -> {};
   public static final WindowHint RESIZABLE = MACOS_RESIZABLE.and((w, v) -> SDLVideo.SDL_SetWindowResizable(w.handle(), v));
   public static final WindowHint DECORATED = (w, v) -> SDLVideo.SDL_SetWindowBordered(w.handle(), v);
   public static final WindowHint AUTO_ICONIFY = (w, v) -> SDLHints.SDL_SetHint("SDL_VIDEO_MINIMIZE_ON_FOCUS_LOSS", v ? "1" : "0");
   public static final WindowHint RESTORED = WindowHint.of(w -> {
      SDLVideo.SDL_RaiseWindow(w.handle());
      SDLVideo.SDL_RestoreWindow(w.handle());
   });

   private WindowHints() {
   }
}
