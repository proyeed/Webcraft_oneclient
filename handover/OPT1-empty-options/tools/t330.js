// OPT1 offline test. Runs recipe 330's _wcGsonGap (from gap.js, same text the recipe inserts) and recipe 331's
// [OPT1] counter against Java reference values made by the engine's own Gson classes (java\ref.json), then a
// save/load round trip of an options.txt with empty values. usage: node t330.js  (writes rt-before.txt / rt-after.txt)
const fs = require('fs'), path = require('path'), cp = require('child_process');
const D = __dirname, { GAP, LINE } = require('./gap.js');
let pass = 0, fail = 0; const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? 'ok   ' : 'FAIL ') + m); };
const ref = JSON.parse(fs.readFileSync(path.join(D, 'java', 'ref.json'), 'utf8'));
function mkT(stubToString) {
  const T = eval('({' + GAP + '})');
  T.makeException = (c, m) => { const e = new Error(m); e.__cls = c; return e; };
  T.invokeVirtual = (o, n, d) => {
    if (n === 'toString' && d === '()Ljava/lang/String;') return stubToString ? '[Stub:com/google/gson/JsonElement]' : o.c.toString;
    if (n === 'isJsonPrimitive') return o.c.prim ? 1 : 0;
    if (n === 'getAsJsonPrimitive') return o;
    if (n === 'getAsString') return o.c.getAsString;
    if (n === 'isString') return o.c.isString ? 1 : 0;
    throw new Error('unexpected ' + n + d);
  };
  return T;
}
const SIG = 'toJson(Lcom/google/gson/JsonElement;)Ljava/lang/String;', G = { __e: 7 };
const log = console.info; let infos = []; console.info = (s) => infos.push(s);
// 1. guards
let T = mkT(false);
ok(T._wcGsonGap(G, 'com/google/gson/Gson', 'toJson(Ljava/lang/Object;)Ljava/lang/String;') === null, 'other Gson method is not answered');
ok(T._wcGsonGap(G, 'com/example/Other', SIG) === null, 'other class is not answered');
ok(T._wcGsonGap({ __cls: 'x' }, 'com/google/gson/Gson', SIG) === null, 'non-engine receiver is not answered');
ok(typeof T._wcGsonGap(G, 'com.google.gson.Gson', SIG) === 'function', 'dotted class name is answered');
const f = T._wcGsonGap(G, 'com/google/gson/Gson', SIG);
ok(f(null) === 'null', 'toJson(null JsonElement) -> "null" as Gson does');
// 2. main path: toString + html-safe = desktop new Gson().toJson for every case
ref.forEach((c, i) => ok(f.call(G, { __e: 100 + i, c }) === c.toJson, 'case ' + i + ' main: ' + c.toJson));
ok(infos.filter(s => s.startsWith('[OPT1] engine Gson.toJson')).length === 1, 'first-use line printed once');
// 3. fallback path (engine JsonElement.toString missing): primitives still match desktop, others throw
const f2 = mkT(true)._wcGsonGap(G, 'com/google/gson/Gson', SIG);
ref.forEach((c, i) => {
  if (c.prim) ok(f2({ __e: 1, c }) === c.toJson, 'case ' + i + ' fallback: ' + c.toJson);
  else { let t = null; try { f2({ __e: 1, c }); } catch (e) { t = e.__cls; } ok(t === 'java/lang/IllegalStateException', 'case ' + i + ' fallback throws (no empty value written)'); }
});
// 4. round trip. Before: the file as JJ's saves left it (every OptionInstance key empty), plus non-codec lines.
const opts = [['ao', 0], ['biomeBlendRadius', 2], ['enableVsync', 0], ['fov', 2], ['gamma', 3], ['graphicsMode', 10], ['preferredGraphicsBackend', 11],
  ['guiScale', 2], ['renderDistance', 2], ['maxFps', 9], ['soundCategory_master', 4], ['mouseSensitivity', 3], ['chatLinks', 1]];
const plain = ['version:4671', 'lang:en_us', 'resourcePacks:["vanilla","file/__mcweb_mod_x.zip",3]', 'key_key.attack:key.mouse.left'];
const before = plain.slice(0, 1).concat(opts.map(([k]) => k + ':'), plain.slice(1)).join('\n') + '\n';
fs.writeFileSync(path.join(D, 'rt-before.txt'), before);
const store = { v: before }; const fakeLS = { getItem: () => store.v, setItem(k, v) { store.v = v; } };
global.window = { localStorage: fakeLS }; global.Storage = function () {}; Storage.prototype.setItem = fakeLS.setItem;
Object.setPrototypeOf(fakeLS, Storage.prototype); delete fakeLS.setItem;
infos = []; eval(LINE);
ok(infos[0] === '[OPT1] options.txt: ' + (opts.length + plain.length) + ' lines, ' + opts.length + ' empty values (localStorage mc:/options.txt at page open)', 'page-open line: ' + infos[0]);
ok(/^\[OPT1\] empty keys: ao, biomeBlendRadius/.test(infos[1] || ''), 'empty keys line: ' + infos[1]);
const java = (file) => cp.execFileSync('java', ['-Dstdout.encoding=UTF-8', '-cp', path.join(D, 'java') + ';' + path.resolve(D, '..', '..', 'B8-b93', 'eng93', 'engine-classes'), 'GsonRef', 'load', file], { encoding: 'utf8' }).trim().split(/\r?\n/);
const lb = java(path.join(D, 'rt-before.txt'));
ok(opts.every(([k]) => lb.some(l => l.startsWith(k + '\tEMPTY'))), 'desktop load of the old file: every empty key parses to "" (codec fails, default kept, as vanilla)');
// Save: Options$3 writes writePrefix(key) + println(GSON.toJson(codec json of the current value)) = defaults here.
const fs2 = f; const lines = before.split('\n').filter(Boolean).map(l => {
  const c = l.indexOf(':'), k = l.slice(0, c), o = opts.find(x => x[0] === k);
  return o ? k + ':' + fs2({ __e: 1, c: ref[o[1]] }) : l; });
infos = []; window.localStorage.setItem('mc:/options.txt', lines.join('\n') + '\n');
fs.writeFileSync(path.join(D, 'rt-after.txt'), store.v);
ok(infos[0] === '[OPT1] options.txt: ' + (opts.length + plain.length) + ' lines, 0 empty values (saved to localStorage mc:/options.txt)', 'save line: ' + infos[0]);
const la = java(path.join(D, 'rt-after.txt'));
opts.forEach(([k, r]) => { const l = la.find(x => x.startsWith(k + '\t')) || ''; const want = ref[r].toJson; ok(l.endsWith('\t' + want) && !l.includes('EMPTY'), 'desktop load after save: ' + l.replace(/\t/g, ' ')); });
ok(plain.every(p => store.v.includes(p + '\n')), 'non-codec lines unchanged');
console.info = log; console.log((fail ? 'FAILED ' : 'ALL PASS ') + pass + ' passed, ' + fail + ' failed');
process.exitCode = fail ? 1 : 0;
