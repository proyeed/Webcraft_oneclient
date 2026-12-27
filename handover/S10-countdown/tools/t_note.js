// Checks how recipe 215's line joins S7-210's note box, on the BUILT slot 4 (everything from S7's code up to function W,
// so S8-213 and S9-214, which sit in the same stretch, run too). usage: t_note.js <slot4.bin>
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const a = src.indexOf('var __s7s='), b = src.indexOf('function W(e){var t;');
if (a < 0 || b < a) throw new Error('S7/S10 code not found');
let now = 0, titleSeen = false; const iv = [], to = [];
const el = { style: {}, hidden: true, setAttribute() {}, textContent: '' };
const store = new Map();
function Storage() {} Storage.prototype.getItem = k => store.has(k) ? store.get(k) : null; Storage.prototype.setItem = function (k, v) { store.set(k, String(v)); };
const localStorage = new Storage();
const C = { bootStage() {}, get titleSeen() { return titleSeen; } };
const document = { body: { appendChild() {} }, createElement: () => el, querySelector: () => ({ content: 'KEY' }) };
const f = new Function('C', 'document', 'performance', 'setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'localStorage', 'Storage', 'window', 'globalThis',
  src.slice(a, b) + ';return {s7:__s7,h:__s10h,S:__s10};');
const env = f(C, document, { now: () => now * 1000 }, (fn, ms) => to.push([now + ms / 1000, fn]), () => {}, fn => iv.push(fn), () => {}, localStorage, Storage,
  { localStorage }, { localStorage, document });
const line = e => { env.h(e); env.s7(e); };
const tick = s => { for (; now < s;) { now++; for (const t of to) if (t[1] && t[0] <= now) { const g = t[1]; t[1] = null; g(); } iv.forEach(g => g()); } };
const res = []; const check = (name, ok) => res.push((ok ? 'PASS ' : 'FAIL ') + name);
tick(3); check('before any data: box shows "estimating", no number', /estimating time left/.test(el.textContent) && !/\d:\d\d/.test(el.textContent) && !el.hidden);
tick(36); line('[mods] client mixin timing: setup=7180ms prepare=5ms apply=19352ms (reused 0/1348)'); tick(37);
check('after compile, no history: still estimating until a reference ratio is possible -> a number', /about \d+:\d\d left · now: Starting Minecraft/.test(el.textContent));
tick(58); line('[INFO] minecraft - Reloading ResourceManager: vanilla'); tick(60);
const parts = el.textContent.split('\n');
check('S7 pass label on line 1, countdown on line 2', parts.length === 2 && /^Loading resources, pass 1/.test(parts[0]) && /^Start-up: about \d+:\d\d left · now: Loading resources, pass 1$/.test(parts[1]));
check('box set to pre-line so the two lines show', el.style.whiteSpace === 'pre-line');
res.push('  text: ' + JSON.stringify(el.textContent));
const fs2 = require('fs'); const out = res.join('\n') + '\n' + (res.every(x => !x.startsWith('FAIL')) ? 'ALL PASS' : 'FAIL') + '\n';
process.stdout.write(out); if (process.argv[3]) fs2.writeFileSync(process.argv[3], out);
