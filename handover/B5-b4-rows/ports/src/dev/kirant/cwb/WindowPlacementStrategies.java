package dev.kirant.cwb;

import com.mojang.blaze3d.platform.Monitor;
import com.mojang.blaze3d.platform.VideoMode;
import com.mojang.blaze3d.platform.Window;
import java.util.ArrayList;
import java.util.List;
import org.lwjgl.sdl.SDLVideo;

/**
 * Task B5 port of Cubes Without Borders' window placement to 26.3 (SDL) and the browser.
 *
 * 26.2 (GLFW): each strategy took the monitor the window was on, computed the window rectangle from it (the monitor's
 * position and video mode, its work area for the safe-area variant, its neighbours for OVERSCAN) and applied it with
 * glfwSetWindowMonitor / glfwMaximizeWindow; Monitor.monitor() was the GLFW handle and MonitorManager.monitors a
 * Long2ObjectMap. 26.3 has no GLFW: Monitor is a record (name, id, video modes, x, y, w, h) on SDL display ids, the
 * manager's map is an Int2ObjectMap, and windows move with SDL_SetWindowPosition / SDL_SetWindowSize /
 * SDL_SetWindowFullscreen / SDL_MaximizeWindow.
 *
 * In Webcraft the "monitors" are the browser's screens. Recipe b5-cwb-screens (js_bridge) publishes them as system
 * properties: webcraft.screens (one entry per screen: index|label|left|top|width|height|availLeft|availTop|availWidth|
 * availHeight|refresh, physical pixels), webcraft.screen.current (the screen the page is on) and webcraft.screen.api
 * (Window Management API state). With the Window Management API granted they come from getScreenDetails() (all
 * screens, currentScreen); without it, or when it is missing or denied, from window.screen (the one screen the page is
 * on). A strategy picks its screen as the mod does and hands it to the browser through webcraft.fullscreen.screen, which
 * the recipe's SDL_SetWindowFullscreen passes to requestFullscreen({screen}). Moving, sizing and maximising a browser
 * window are the browser's (a page cannot do them), so SDL_SetWindowPosition / SDL_SetWindowSize / SDL_MaximizeWindow
 * succeed without effect in Webcraft's SDL layer; the window rectangle the mod computes is still kept on the Window.
 */
public final class WindowPlacementStrategies {
   public static WindowPlacementStrategy BIND_TO_MONITOR = (window, monitor, videoMode) -> {
      window.x = monitor.x();
      window.y = monitor.y();
      window.width = videoMode.getWidth();
      window.height = videoMode.getHeight();
      bindToMonitor(window, monitor, videoMode);
   };
   public static WindowPlacementStrategy FILL_MONITOR = (window, monitor, videoMode) -> {
      window.x = monitor.x();
      window.y = monitor.y();
      window.width = monitor.currentMode().getWidth();
      window.height = monitor.currentMode().getHeight();
      moveAndResize(window, monitor);
   };
   public static WindowPlacementStrategy FILL_MONITOR_SAFE_AREA = (window, monitor, videoMode) -> {
      int[] area = workArea(monitor);
      window.x = area[0];
      window.y = area[1];
      window.width = area[2];
      window.height = area[3];
      maximize(window, monitor);
   };
   public static WindowPlacementStrategy OVERSCAN = (window, monitor, videoMode) -> {
      boolean left = false;
      boolean right = false;
      boolean up = false;
      boolean down = false;

      for (Monitor otherMonitor : monitors(window)) {
         left |= otherMonitor.x() < monitor.x();
         right |= otherMonitor.x() > monitor.x();
         up |= otherMonitor.y() < monitor.y();
         down |= otherMonitor.y() > monitor.y();
      }

      window.x = monitor.x() + (left ? 0 : (right ? -2 : -1));
      window.y = monitor.y() + (up ? 0 : (down ? -2 : -1));
      window.width = monitor.currentMode().getWidth() + (left & right & !(up & down) ? 0 : 2);
      window.height = monitor.currentMode().getHeight() + (up & down ? 0 : 2);
      moveAndResize(window, monitor);
   };
   public static WindowPlacementStrategy MAXIMIZE = (window, monitor, videoMode) -> maximize(window, monitor);

   private static void bindToMonitor(Window window, Monitor monitor, VideoMode videoMode) {
      target(monitor);
      SDLVideo.SDL_SetWindowFullscreen(window.handle(), true);
   }

   private static void moveAndResize(Window window, Monitor monitor) {
      target(monitor);
      SDLVideo.SDL_SetWindowPosition(window.handle(), window.x, window.y);
      SDLVideo.SDL_SetWindowSize(window.handle(), window.width, window.height);
   }

   private static void maximize(Window window, Monitor monitor) {
      target(monitor);
      SDLVideo.SDL_MaximizeWindow(window.handle());
   }

   /** The browser screen a placement goes to (read by recipe b5-cwb-screens when the page enters fullscreen). */
   private static void target(Monitor monitor) {
      System.setProperty("webcraft.fullscreen.screen", String.valueOf(monitor.id()));
   }

   // ---- browser screens as 26.3 Monitors ----

   /** The screen the page is on (26.2: MonitorManager.findBestMonitor(window)); the game's own monitor without the recipe. */
   public static Monitor monitorFor(Window window) {
      List<Monitor> all = browserScreens();
      if (!all.isEmpty()) {
         int current = parse(System.getProperty("webcraft.screen.current"), 0);
         for (Monitor m : all) {
            if (m.id() == current) return m;
         }
         return all.get(0);
      }
      return window.findBestMonitor();
   }

   /** Every screen (26.2: window.monitorManager.monitors.values()). */
   private static List<Monitor> monitors(Window window) {
      List<Monitor> all = browserScreens();
      if (!all.isEmpty()) return all;
      return new ArrayList<>(window.monitorManager.monitors.values());
   }

   /** Work area (26.2: glfwGetMonitorWorkarea): the screen's avail rectangle. */
   private static int[] workArea(Monitor monitor) {
      String[] f = entry(monitor.id());
      if (f != null) {
         return new int[]{parse(f[6], monitor.x()), parse(f[7], monitor.y()), parse(f[8], monitor.w()), parse(f[9], monitor.h())};
      }
      return new int[]{monitor.x(), monitor.y(), monitor.w(), monitor.h()};
   }

   private static List<Monitor> browserScreens() {
      List<Monitor> out = new ArrayList<>();
      String all = System.getProperty("webcraft.screens");
      if (all == null || all.isEmpty()) return out;
      for (String s : all.split(";")) {
         String[] f = s.split("\\|", -1);
         if (f.length < 11) continue;
         int w = parse(f[4], 0), h = parse(f[5], 0);
         if (w <= 0 || h <= 0) continue;
         VideoMode mode = new VideoMode(w, h, 8, 8, 8, parse(f[10], 0));
         out.add(new Monitor(f[1], parse(f[0], 0), List.of(mode), mode, parse(f[2], 0), parse(f[3], 0), w, h));
      }
      return out;
   }

   private static String[] entry(int id) {
      String all = System.getProperty("webcraft.screens");
      if (all == null) return null;
      for (String s : all.split(";")) {
         String[] f = s.split("\\|", -1);
         if (f.length >= 11 && parse(f[0], -1) == id) return f;
      }
      return null;
   }

   private static int parse(String s, int dflt) {
      try {
         return s == null ? dflt : (int)Math.round(Double.parseDouble(s));
      } catch (NumberFormatException e) {
         return dflt;
      }
   }

   private WindowPlacementStrategies() {
   }
}
