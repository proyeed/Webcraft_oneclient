// S33: micro-benchmark of the String.replace(CC) intrinsic forms. Run with KiroCrew.exe (ELECTRON_RUN_AS_NODE=1).
'use strict';
const OLD = function (e) { return function (e, t, a, n) { a = String.fromCharCode(a); return t.indexOf(a) < 0 ? t : t.split(a).join(String.fromCharCode(n)) } };
const RA = function (e) { return function (e, t, a, n) { a = String.fromCharCode(a); return t.indexOf(a) < 0 ? t : t.replaceAll(a, String.fromCharCode(n)) } };
const MEMO = function (e) {
  const m = new Map();
  return function (e, t, a, n) {
    var c = 256 < t.length ? void 0 : m.get(t), k = a << 16 | n, r;
    if (void 0 !== c && c.k === k) return c.v;
    r = String.fromCharCode(a); r = t.indexOf(r) < 0 ? t : t.split(r).join(String.fromCharCode(n));
    if (256 >= t.length) { 65536 <= m.size && m.clear(); m.set(t, { k: k, v: r }) }
    return r;
  };
};
// inputs: dotted class names like Class.getName() (same string objects reused), plus fresh concatenations
const pk = ['net.minecraft.world.level.block.state', 'org.spongepowered.asm.mixin.injection', 'java.lang', 'it.unimi.dsi.fastutil.objects', 'com.llamalad7.mixinextras.injector'];
const names = [];
for (let i = 0; i < 3000; i++) names.push(pk[i % pk.length] + '.Cls' + i + (i % 7 ? '' : '$Inner'));
const flat = names.map(s => (s + ' ').slice(0, -1)); // flattened, hash computed on first use
function run(label, f, fresh) {
  let x = 0; const t0 = process.hrtime.bigint(), N = 3000000;
  for (let i = 0; i < N; i++) {
    const s = fresh ? pk[i % 5] + '.Cls' + (i % 3000) : flat[i % 3000];
    x += f(null, s, 46, 47).length;
  }
  const ns = Number(process.hrtime.bigint() - t0) / N;
  console.log(label.padEnd(26), (fresh ? 'fresh' : 'same ').padEnd(6), ns.toFixed(1), 'ns/call', x);
}
for (let round = 0; round < 3; round++) {
  for (const fresh of [false, true]) {
    run('old split/join', OLD(), fresh); run('replaceAll', RA(), fresh); run('memo', MEMO(), fresh);
  }
}
