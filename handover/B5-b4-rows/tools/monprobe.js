() => {
  // B5 test helper (read-only): what the game's MonitorManager / Window hold, and what the browser says about screens.
  const rt = globalThis.__minecraftEngineSite && globalThis.__minecraftEngineSite.engine && globalThis.__minecraftEngineSite.engine.runtime;
  const out = { screen: null, extended: null, details: typeof window.getScreenDetails, game: {} };
  try { const s = window.screen; out.screen = { w: s.width, h: s.height, aw: s.availWidth, ah: s.availHeight, al: s.availLeft, at: s.availTop, l: s.left, t: s.top, dpr: devicePixelRatio, ext: s.isExtended }; } catch (e) { out.screenErr = String(e); }
  const S = (x) => { try { return x == null ? null : String(x); } catch (e) { return '?'; } };
  const iv = (o, n, d, a) => rt.invokeVirtual(o, n, d, a || []);
  try {
    const mc = rt.invokeStatic('net/minecraft/client/Minecraft', 'getInstance', '()Lnet/minecraft/client/Minecraft;', []);
    const win = iv(mc, 'getWindow', '()Lcom/mojang/blaze3d/platform/Window;');
    out.game.window = { x: rt.getField(win, 'com/mojang/blaze3d/platform/Window', 'x', 'I'), y: rt.getField(win, 'com/mojang/blaze3d/platform/Window', 'y', 'I'),
      w: rt.getField(win, 'com/mojang/blaze3d/platform/Window', 'width', 'I'), h: rt.getField(win, 'com/mojang/blaze3d/platform/Window', 'height', 'I') };
    const m = iv(win, 'findBestMonitor', '()Lcom/mojang/blaze3d/platform/Monitor;');
    out.game.best = m ? { str: S(iv(m, 'toString', '()Ljava/lang/String;')), id: iv(m, 'id', '()I'), x: iv(m, 'x', '()I'), y: iv(m, 'y', '()I'), w: iv(m, 'w', '()I'), h: iv(m, 'h', '()I'),
      mode: S(iv(m, 'currentMode', '()Lcom/mojang/blaze3d/platform/VideoMode;')) } : null;
    const mm = rt.getField(win, 'com/mojang/blaze3d/platform/Window', 'monitorManager', 'Lcom/mojang/blaze3d/platform/MonitorManager;');
    const map = mm && rt.getField(mm, 'com/mojang/blaze3d/platform/MonitorManager', 'monitors', 'Lit/unimi/dsi/fastutil/ints/Int2ObjectMap;');
    out.game.monitors = map ? iv(map, 'size', '()I') : null;
    out.game.mapStr = map ? S(iv(map, 'toString', '()Ljava/lang/String;')) : null;
  } catch (e) { out.gameErr = String(e && (e.detailMessage || e.message) || e).slice(0, 300); }
  try {
    // Debugify MC-59810: the OS Debugify sees, and what its own config holds for the fix
    out.osName = rt.invokeStatic('java/lang/System', 'getProperty', '(Ljava/lang/String;)Ljava/lang/String;', ['os.name']);
    out.forceMac = rt.invokeStatic('java/lang/System', 'getProperty', '(Ljava/lang/String;)Ljava/lang/String;', ['debugify.forceMacFixes']);
    const os = rt.invokeStatic('dev/isxander/debugify/fixes/OS', 'getOperatingSystem', '()Ldev/isxander/debugify/fixes/OS;', []);
    out.debugifyOS = S(rt.invokeVirtual(os, 'name', '()Ljava/lang/String;', []));
    const cfg = rt.getStatic('dev/isxander/debugify/Debugify', 'CONFIG', 'Ldev/isxander/debugify/config/DebugifyConfig;');
    const map = cfg && rt.invokeVirtual(cfg, 'getBugFixes', '()Ljava/util/Map;', []);
    const ms = map ? S(rt.invokeVirtual(map, 'toString', '()Ljava/lang/String;', [])) : null;
    out.mc59810 = ms ? (ms.match(/BugFixData\[bugId=MC-59810[^\]]*\]=(true|false)/) || ['not registered'])[0] : null;
    out.screenProps = ['webcraft.screens', 'webcraft.screen.current', 'webcraft.screen.api', 'webcraft.fullscreen.screen'].map(k => k + '=' + rt.invokeStatic('java/lang/System', 'getProperty', '(Ljava/lang/String;)Ljava/lang/String;', [k]));
    out.fullscreenElement = !!document.fullscreenElement;
  } catch (e) { out.debugifyErr = String(e && (e.detailMessage || e.message) || e).slice(0, 300); }
  try { out.cwbPlacement = globalThis.__webcraftCwbPlacement || null; } catch (e) {}
  try { out.polyProbe = globalThis.__b5PolyProbe || null; } catch (e) {}
  return JSON.stringify(out);
}
