import java.util.*;
public class Shape {
  static Object hook; java.util.List<String> players = new ArrayList<>();
  // A: like the port (for-each, locals scoped in the loop)
  void a(Object src, double x, double y, double z, float r, boolean fire) {
    if (hook != null && fire) return;
    Object center = new Object(); StringBuilder explosion = new StringBuilder(); int blockCount = explosion.length();
    Object particle = explosion.length() > 1 ? center : src;
    for (String player : players) {
      if (player.length() < 4) { Optional<String> kb = Optional.ofNullable(player); System.out.println(kb.isPresent() ? 1 : 0); }
    }
  }
  // C: loop variables declared before the loop
  void c(Object src, double x, double y, double z, float r, boolean fire) {
    if (hook != null && fire) return;
    Object center = new Object(); StringBuilder explosion = new StringBuilder(); int blockCount = explosion.length();
    Object particle = explosion.length() > 1 ? center : src;
    Iterator<String> it = players.iterator(); String player = null; Optional<String> kb = null;
    while (it.hasNext()) {
      player = it.next();
      if (player.length() < 4) { kb = Optional.ofNullable(player); System.out.println(kb.isPresent() ? 1 : 0); }
    }
  }
}