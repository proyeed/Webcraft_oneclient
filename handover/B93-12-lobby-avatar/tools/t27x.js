// Offline test of recipes 271 and 272, cut from the BUILT translator (argv[2]).
const fs = require('fs'), crypto = require('crypto');
const src = fs.readFileSync(process.argv[2], 'utf8');
const R = f => JSON.parse(fs.readFileSync(__dirname + '/../recipes/' + f, 'utf8'))[0];
const r71 = R('271-B93-12-view-and-present-log.json'), r72 = R('272-B93-12-bundle-xml-dom.json');
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
ok(src.split(r71.replacement).length - 1 === 1, '271 present x1');
ok(src.split(r72.replacement).length - 1 === 1, '272 present x1');
// 272
const add = r72.replacement.slice(0, r72.replacement.length - r72.anchor.length), logs = [];
const run = (L, p) => { new Function('globalThis', 'console', 'atob', 'L', 'p', add)({}, { info: m => logs.push(m), warn: m => logs.push('W ' + m) }, s => Buffer.from(s, 'base64').toString('binary'), L, p); return L; };
let L = run([{ filename: 'polyplus.jar' }, { filename: 'webcraft-awt-standins.jar' }], new Set(['polyplus.jar']));
const j = L.find(x => x.filename === 'webcraft-xml-dom.jar');
const want = crypto.createHash('sha256').update(fs.readFileSync(__dirname + '/../webcraft-xml-dom.jar')).digest('hex');
ok(j && crypto.createHash('sha256').update(Buffer.from(j.bytes)).digest('hex') === want, '272 adds webcraft-xml-dom.jar, bytes = B93-12-lobby-avatar\\webcraft-xml-dom.jar (' + want.slice(0, 16) + ')');
ok(run([{ filename: 'a.jar' }], new Set(['a.jar', 'webcraft-xml-dom.jar'])).length === 1, '272 switched off in the mod list: respected');
ok(run([], new Set()).length === 0, '272 no mods: vanilla stays vanilla');
// 271 with a fake page and runtime
const out = [], timers = [];
const P = function () {}; P.prototype.bindFramebuffer = function () {}; P.prototype.drawElements = function () {}; P.prototype.clear = function () {};
const canvas = { width: 1960, height: 931, clientWidth: 1568, clientHeight: 745 };
const rt = { invokeStatic: () => ({}), invokeVirtual: (o, n) => ({ getWindow: {}, getWidth: 1960, getHeight: 931, getScreenWidth: 1568, getScreenHeight: 745, getGuiScale: 3 })[n], getStatic: () => 60 };
const g = { document: { getElementById: () => canvas }, devicePixelRatio: 1.25, __minecraftWebPixelRatio: () => 1.25, WebGL2RenderingContext: P,
  requestAnimationFrame: f => { g._raf = f; }, __minecraftEngineSite: { engine: { runtime: rt } } };
const body = r71.replacement.replace(/^engineTitle:function\(\)\{try\{/, '').split('}catch(_b9312){}')[0];
new Function('globalThis', 'console', 'setInterval', 'clearInterval', body)(g, { info: m => out.push(m) }, f => { timers.push(f); return 1; }, () => {});
const ctx = new P();
for (let k = 0; k < 30; k++) { ctx.bindFramebuffer(36160, null); ctx.drawElements(); if (k % 3 === 0) g._raf(0); else g._raf(0); }
timers[0]();
ok(out.length === 1 && /canvas backing 1960x931, CSS 1568x745, devicePixelRatio 1.25/.test(out[0]) && /Window framebuffer 1960x931, screen 1568x745, GUI scale 3/.test(out[0]) && /game 60 FPS/.test(out[0]) && /frames that drew to the canvas \d+ \(WebGL2\)/.test(out[0]), '271 line: ' + out[0]);
console.log(fails ? fails + ' FAILED' : 'ALL PASS');
