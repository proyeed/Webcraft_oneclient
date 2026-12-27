// Offline test of Webcraft beta.93's own canvas sizing (SDLBrowser.syncCanvasBackingStore, @JSBody body copied
// verbatim from target_teavm_263/vendor/lwjgl/org/lwjgl/sdl/SDLBrowser.java at ace3e3b) and of js_boot_main's It().
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
const window = { devicePixelRatio: 1, matchMedia: () => ({ matches: false }) };
const matchMedia = window.matchMedia;
const sync = new Function('canvas', 'highDensity', 'window', 'matchMedia',
  "if (!canvas || canvas.clientWidth <= 0 || canvas.clientHeight <= 0) return;" +
  " var r = highDensity ? (window.devicePixelRatio || 1) : 1;" +
  " if (highDensity && typeof window.__minecraftWebPixelRatio === 'function') { r = window.__minecraftWebPixelRatio(canvas) || r; }" +
  " else if (r > 2 && window.matchMedia && matchMedia('(pointer: coarse)').matches) { r = 2; }" +
  " var w = Math.max(1, Math.round(canvas.clientWidth * r) | 0), h = Math.max(1, Math.round(canvas.clientHeight * r) | 0);" +
  " if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }");
const mismatch = (w, h, pw, ph) => Math.abs(pw / w - ph / h) * Math.min(w, h) > 2.0;  // SDLBrowser.aspectMismatch
function cv(cw, ch) { return { width: 300, height: 150, clientWidth: cw, clientHeight: ch }; }
// 1. canvas still hidden (client 0x0): nothing set yet (stays 300x150), SDL marks resizeDirty and retries next frame
let c = cv(0, 0); sync(c, true, window, matchMedia); ok(c.width === 300 && c.height === 150, '1 hidden canvas: stays at the 300x150 default until it has a size (SDL retries: resizeDirty)');
// 2. 1920x1080 at dpr 1
window.devicePixelRatio = 1; c = cv(1920, 1080); sync(c, true, window, matchMedia); ok(c.width === 1920 && c.height === 1080, '2 1920x1080 dpr 1 -> buffer ' + c.width + 'x' + c.height);
ok(mismatch(1920, 1080, 300, 150), '2 the aspect check flags 300x150 against 1920x1080 (SDL logs "[sdl-web] repaired canvas aspect")');
// 3. 1920x1080 CSS at dpr 1.25 (JJ's Windows scaling)
window.devicePixelRatio = 1.25; c = cv(1920, 1080); sync(c, true, window, matchMedia); ok(c.width === 2400 && c.height === 1350, '3 1920x1080 dpr 1.25 -> buffer ' + c.width + 'x' + c.height);
ok(!mismatch(1920, 1080, c.width, c.height), '3 buffer aspect equals client aspect');
// 4. JJ's page area (1568 CSS wide, ~745 high at the screenshot's scale), dpr 1.25
c = cv(1254, 596); sync(c, true, window, matchMedia); ok(c.width === 1568 && c.height === 745, '4 1254x596 CSS dpr 1.25 -> ' + c.width + 'x' + c.height);
// 5. resize: window made smaller, then larger
c.clientWidth = 1000; c.clientHeight = 600; sync(c, true, window, matchMedia); ok(c.width === 1250 && c.height === 750, '5 resize to 1000x600 -> ' + c.width + 'x' + c.height);
c.clientWidth = 1536; c.clientHeight = 864; sync(c, true, window, matchMedia); ok(c.width === 1920 && c.height === 1080, '5 resize to 1536x864 -> ' + c.width + 'x' + c.height);
// 6. low-density mode (setHighPixelDensity(false)) and a Webcraft pixel ratio function
c = cv(1920, 1080); sync(c, false, window, matchMedia); ok(c.width === 1920 && c.height === 1080, '6 highDensity off: buffer = client size');
window.__minecraftWebPixelRatio = () => 0.8; c = cv(1920, 1080); sync(c, true, window, matchMedia); ok(c.width === 1536 && c.height === 864 && !mismatch(1920, 1080, 1536, 864), '6 weak-GPU ratio 0.8: buffer 1536x864, same aspect');
// 7. JJ's GL-init reading 300x911: only the width was unsized at that moment; the first sync fixes both
delete window.__minecraftWebPixelRatio; window.devicePixelRatio = 1.25; c = { width: 300, height: 911, clientWidth: 1254, clientHeight: 729 }; sync(c, true, window, matchMedia);
ok(c.width === 1568 && c.height === 911, '7 300x911 -> ' + c.width + 'x' + c.height + ' on the first sync');
console.log(fails ? fails + ' FAILED' : 'ALL PASS');
