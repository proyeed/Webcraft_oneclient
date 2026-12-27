// Recipe 213 cut from the built slot 4, run against a fake localStorage. Checks: the page-open line for no/old/new
// options.txt; a save that changes the pack list logs once; the same list again logs nothing; setItem's value and
// return pass through. usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t213.js <slot4>
const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8');
const a = s.indexOf('(function(){try{var __s8k='), b = s.indexOf('function W(e){var t;', a);
if (a < 0 || b < 0) throw new Error('213 not found');
const code = s.slice(a, b);
let fail = 0; const ok = (c, m) => { if (!c) { fail++; console.log('FAIL', m); } else console.log('ok  ', m); };
function run(initial) {
  const lines = [];
  function Storage() { this.m = new Map(); }
  Storage.prototype.getItem = function (k) { return this.m.has(k) ? this.m.get(k) : null; };
  Storage.prototype.setItem = function (k, v) { this.m.set(k, String(v)); return 'orig-ret'; };
  const ls = new Storage(); if (initial != null) ls.m.set('mc:/options.txt', initial);
  const window = { localStorage: ls };
  new Function('window', 'Storage', 'console', code)(window, Storage, { info: (x) => lines.push(x) });
  return { ls, lines, Storage };
}
const four = 'resourcePacks:["vanilla","file/__mcweb_mod_iris_assets.zip","file/__mcweb_mod_sodium_assets.zip","file/__mcweb_mod_x_assets.zip","file/__mcweb_mod_y_assets.zip"]';
let r = run(null); ok(/not saved yet/.test(r.lines[0]), 'first start: ' + r.lines[0]);
const ret = r.ls.setItem('mc:/options.txt', 'version:4\nresourcePacks:["vanilla"]\nlang:en_us');
ok(ret === 'orig-ret' && r.ls.getItem('mc:/options.txt').indexOf('lang:en_us') > 0, 'setItem value and return unchanged');
ok(/saved: 1 resource pack\(s\), 0 of them/.test(r.lines[1] || ''), 'save logged: ' + r.lines[1]);
r.ls.setItem('mc:/options.txt', 'version:4\nresourcePacks:["vanilla"]\nlang:de_de');
ok(r.lines.length === 2, 'same pack list again: no new line');
r.ls.setItem('mc:/options.txt', 'version:4\n' + four);
ok(/saved: 5 resource pack\(s\), 4 of them/.test(r.lines[2] || ''), 'mod packs saved: ' + r.lines[2]);
r.ls.setItem('other', 'x'); ok(r.lines.length === 3, 'other keys not logged');
r = run('version:4\n' + four + '\n'); ok(/at page open: 5 resource pack\(s\), 4 of them/.test(r.lines[0]), 'later start: ' + r.lines[0]);
console.log(fail ? 'FAILED ' + fail : 'ALL PASS');
