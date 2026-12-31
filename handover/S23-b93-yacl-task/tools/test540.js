// S21 offline check of recipe 540: runs the old and new M1 block texts (taken from the recipe JSON) on the same
// wrapper inputs and compares the args after the block and the copyOf calls. Run with KiroCrew.exe as Node.
const fs = require('fs');
const R = JSON.parse(fs.readFileSync(__dirname + '/../recipes/540-S21-hook-m1-key-test.json', 'utf8'));
const tr = fs.readFileSync('C:/Users/JJ/.kiro/crew/workspace/webcraft-goal/handover/S20-b93-lookup-paths/src/s19L/jvm_js_translator.js', 'utf8');
// the whole M1 block: from the anchor to the end of its braces
function block(startText) {
  const i = tr.indexOf(R[1].anchor); let j = i, dep = 0;
  for (; j < tr.length; j++) { const c = tr[j]; if (c === '{') dep++; else if (c === '}') { dep--; if (dep === 0) break; } }
  const old = tr.slice(i, j + 1); return startText === 'old' ? old : old.replace(R[1].anchor, R[1].replacement);
}
const OLD = block('old'), NEW = block('new');
function ih(d) { // descriptor params, as the translator's parser returns them
  const p = []; let i = 1;
  while (d[i] !== ')') { let s = i; while (d[i] === '[') i++; if (d[i] === 'L') i = d.indexOf(';', i) + 1; else i++; p.push(d.slice(s, i)); }
  return { params: p };
}
const mk = src => new Function('m', 'd', 'a', 't', 'ih', 'S21k', src + ';return a');
const fOld = mk(OLD), fNew = mk(NEW);
const T = n => ({ __cls: n });
function tObj(log) {
  return { isInstanceOf: (v, c) => v.__cls === c, invokeStatic: (c, n, d, x) => { log.push(c + '.' + n); return { __cls: c, copyOf: x[0] }; } };
}
const IM = 'Lcom/google/common/collect/', keys = [
  '<clinit>()V', 'bar()V', 'foo(Ljava/util/List;)V', 'foo(' + IM + 'ImmutableList;)V', 'foo(I' + IM + 'ImmutableMap;J)V',
  'baz(I)' + IM + 'ImmutableSet;', 'arr([' + IM + 'ImmutableList;)V', 'two(' + IM + 'ImmutableSet;' + IM + 'ImmutableCollection;)Z',
  'other(' + IM + 'ImmutableTable;)V', 'nodef(' + IM + 'ImmutableList;)V', 'nodef2(I)V', 'x(Lcom/example/Immutable;)V'];
let n = 0, diffs = 0, copied = 0, skipped = 0;
for (const m of keys) for (const withDef of [true, false]) for (const argKind of ['engine', 'plain', 'null', 'imm']) {
  const desc = m.slice(m.indexOf('('));
  const def = { name: m.slice(0, m.indexOf('(')), descriptor: desc };
  const mkD = () => ({ _engInit: withDef ? { name: '<clinit>', descriptor: '()V' } : undefined, methodDefs: withDef && !m.startsWith('nodef') ? { [m]: Object.assign({}, def) } : {} });
  const np = ih(desc).params.length, args = () => Array.from({ length: np }, (_, k) =>
    argKind === 'null' ? null : argKind === 'engine' ? { __cls: 'x/Engine' + k, __e: 5 } : argKind === 'imm' ? { __cls: 'com/google/common/collect/ImmutableList', __e: 1 } : { __cls: 'x/P' });
  for (let rep = 0; rep < 2; rep++) {
    const d1 = mkD(), d2 = mkD(), l1 = [], l2 = [];
    const S21k = 0 <= m.indexOf('"Lcom/google/common/collect/Immutable"'.slice(1, -1));
    const o = fOld(m, d1, args(), tObj(l1), ih), w = fNew(m, d2, args(), tObj(l2), ih, S21k);
    n++; if (l1.length) copied++; if (!S21k) skipped++; const same = JSON.stringify(o) === JSON.stringify(w) && l1.join() === l2.join();
    if (!same) { diffs++; console.log('DIFF', m, withDef, argKind, JSON.stringify(o), JSON.stringify(w), l1, l2); }
  }
}
console.log('cases', n, 'old copied args in', copied, 'new skipped lookup in', skipped, 'diffs', diffs);
