package dev.microcontrollers.betterscreens.hook;

import com.mojang.blaze3d.platform.InputConstants;
import dev.microcontrollers.betterscreens.config.BetterScreensConfig;
import java.util.AbstractMap.SimpleImmutableEntry;
import net.minecraft.client.Minecraft;

// Task B4 port to 26.3: InputConstants.grabOrReleaseMouse(window, cursorMode, x, y) became grabMouse(window, x, y) and
// releaseMouse(window, x, y). The mod called it with 212993 (GLFW_CURSOR_NORMAL), which is the release, so it calls
// releaseMouse with the same position. Everything else is the mod's code, unchanged (nested classes are not replaced).
public class ScreenMouseHook {
   private static SimpleImmutableEntry<Double, Double> savedPositionedP1 = null;
   private static ScreenMouseHook.SavedPosition savedPosition = null;

   public static void saveCursorOriginal(double xPos, double yPos) {
      savedPositionedP1 = new SimpleImmutableEntry<>(xPos, yPos);
   }

   public static void saveCursorMiddle(double middleX, double middleY) {
      if (((BetterScreensConfig) BetterScreensConfig.CONFIG.instance()).enabled && ((BetterScreensConfig) BetterScreensConfig.CONFIG.instance()).dontResetCursor) {
         if (savedPositionedP1 != null) {
            SimpleImmutableEntry<Double, Double> cursorPos = savedPositionedP1;
            savedPosition = new ScreenMouseHook.SavedPosition(new SimpleImmutableEntry<>(middleX, middleY), cursorPos);
         }
      }
   }

   public static SimpleImmutableEntry<Double, Double> loadCursor(double middleX, double middleY) {
      if (((BetterScreensConfig) BetterScreensConfig.CONFIG.instance()).enabled && ((BetterScreensConfig) BetterScreensConfig.CONFIG.instance()).dontResetCursor) {
         ScreenMouseHook.SavedPosition lastPosition = savedPosition == null
               || ((BetterScreensConfig) BetterScreensConfig.CONFIG.instance()).cursorResetTimer != 0L
                  && savedPosition.savedAt.passedTimeMillis() >= ((BetterScreensConfig) BetterScreensConfig.CONFIG.instance()).cursorResetTimer
            ? null
            : savedPosition;
         savedPosition = null;
         if (lastPosition != null && Math.abs(lastPosition.middle.getKey() - middleX) < 1.0 && Math.abs(lastPosition.middle.getValue() - middleY) < 1.0) {
            InputConstants.releaseMouse(Minecraft.getInstance().getWindow(), lastPosition.cursor.getKey(), lastPosition.cursor.getValue());
            return lastPosition.cursor;
         } else {
            return null;
         }
      } else {
         return null;
      }
   }

   public static class SavedPosition {
      public final SimpleImmutableEntry<Double, Double> middle;
      public final SimpleImmutableEntry<Double, Double> cursor;
      public final ScreenMouseHook.TimeMark savedAt;

      public SavedPosition(SimpleImmutableEntry<Double, Double> middle, SimpleImmutableEntry<Double, Double> cursor) {
         this.middle = middle;
         this.cursor = cursor;
         this.savedAt = ScreenMouseHook.TimeMark.now();
      }
   }

   public record TimeMark(long timeMark) {
      public long passedTimeMillis() {
         return this.timeMark == 0L ? Long.MAX_VALUE : System.currentTimeMillis() - this.timeMark;
      }

      public static ScreenMouseHook.TimeMark now() {
         return new ScreenMouseHook.TimeMark(System.currentTimeMillis());
      }
   }
}
