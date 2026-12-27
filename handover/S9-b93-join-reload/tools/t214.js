// Recipe 214 cut from a built slot 4 (dry-run dump), run against a fake localStorage.
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t214.js <boot_4.js>
const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8');
const a = s.indexOf('(function(){try{var __s9k='); const b = s.indexOf('})();', a) + 5;
if (a < 0) throw new Error('214 not found');
const code = s.slice(a, b);
let fail = 0; const ok = (c, m) => { if (!c) fail++; console.log(c ? 'ok  ' : 'FAIL', m); };
function Storage() { this.m = new Map(); }
Storage.prototype.getItem = function (k) { return this.m.has(k) ? this.m.get(k) : null; };
Storage.prototype.setItem = function (k, v) { this.m.set(k, String(v)); return 'r'; };
const ls = new Storage(); ls.m.set('mc:/options.txt', 'resourcePacks:["vanilla","file/__mcweb_mod_a.zip","file/b.zip"]');
const lines = [];
new Function('window', 'Storage', 'console', code)({ localStorage: ls }, Storage, { info: (x) => lines.push(x) });
ok(lines.length === 0, 'nothing at page open');
ok(ls.setItem('mc:/options.txt', 'lang:x\nresourcePacks:["vanilla","file/__mcweb_mod_a.zip","file/b.zip"]') === 'r' && lines.length === 0, 'same list: no line, return passes through');
ls.setItem('mc:/options.txt', 'resourcePacks:["vanilla","file/b.zip","file/__mcweb_mod_a.zip"]');
ok(/same packs in a new order/.test(lines[0] || ''), 'order only: ' + lines[0]);
ls.setItem('mc:/options.txt', 'resourcePacks:["vanilla","file/b.zip"]');
ok(/removed \["file\/__mcweb_mod_a.zip"\]/.test(lines[1] || ''), 'removed: ' + lines[1]);
ls.setItem('mc:/options.txt', 'resourcePacks:["vanilla","file/b.zip","file/c.zip"]');
ok(/added \["file\/c.zip"\]/.test(lines[2] || ''), 'added: ' + lines[2]);
ls.setItem('other', 'resourcePacks:[]'); ok(lines.length === 3, 'other key ignored');
console.log(fail ? 'FAILED ' + fail : 'ALL PASS');
