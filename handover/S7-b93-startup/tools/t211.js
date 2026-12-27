// Recipe 211 stamp logic, cut from the built slot6, run against fake storage: open A, B, A, B, then a new build C.
// Prints which IndexedDB databases each open deletes. usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t211.js <boot_6.js>
const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8');
const a = s.indexOf('var __s7seen=[];'), b = s.indexOf('localStorage.setItem("webcraft.offline.build.stamps.s7",JSON.stringify(__s7seen))}catch(e){}}');
if (a < 0 || b < 0) throw new Error('211 code not found');
const code = s.slice(a, b) + 'localStorage.setItem("webcraft.offline.build.stamps.s7",JSON.stringify(__s7seen))}catch(e){}}';
const store = new Map();
const localStorage = { getItem: (k) => (store.has(k) ? store.get(k) : null), setItem: (k, v) => store.set(k, String(v)) };
const sessionStorage = { removeItem() {} };
let deleted;
const indexedDB = { deleteDatabase: (n) => deleted.push(n) };
const f = new Function('localStorage', 'sessionStorage', 'indexedDB', 'console', 'y', 'var $=localStorage.getItem("webcraft.offline.build.stamp")||"";' + code);
let fail = 0;
const want = { A1: [], B1: ['minecraft-web-shader-cache', 'minecraft_web263_mxcache'], A2: ['minecraft-web-shader-cache'], B2: ['minecraft-web-shader-cache'], A3: ['minecraft-web-shader-cache'], C1: ['minecraft-web-shader-cache', 'minecraft_web263_mxcache'], B3: ['minecraft-web-shader-cache', 'minecraft_web263_mxcache'], A4: ['minecraft-web-shader-cache', 'minecraft_web263_mxcache'] };
const seq = ['A1', 'B1', 'A2', 'B2', 'B2x', 'A3', 'C1', 'B3', 'A4'];
for (const step of seq) {
  if (step === 'B2x') { deleted = []; f(localStorage, sessionStorage, indexedDB, { info() {} }, 'B'); if (deleted.length) { fail++; console.log('B again: deleted', deleted); } continue; }
  deleted = [];
  f(localStorage, sessionStorage, indexedDB, { info() {} }, step[0]);
  const ok = JSON.stringify(deleted) === JSON.stringify(want[step]);
  if (!ok) fail++;
  console.log(step, ok ? 'ok  ' : 'FAIL', 'deleted', JSON.stringify(deleted), 'seen', store.get('webcraft.offline.build.stamps.s7'));
}
console.log(fail ? 'FAILED ' + fail : 'ALL PASS');
