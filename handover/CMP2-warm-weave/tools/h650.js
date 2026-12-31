// CMP2 harness for recipe 650's rule: takes the rule factory text out of the recipe JSON (exactly what ships) and checks
// (1) its SHA-256 against Node crypto, (2) plugin identity checks (matching bytes, one flipped byte, missing class,
// a class that must be absent), (3) for every mixin of the 5 analyzed configs and both values of Polydium's flag:
// rule says "inert" only where the bytecode walker proved preApply/postApply do nothing (and how often they agree),
// (4) the same for a mutant rule (one Polydium test dropped), which must be caught.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const D = path.join(__dirname, '..');
const rec = JSON.parse(fs.readFileSync(path.join(D, 'recipes', '650-CMP2-inert-plugin-callbacks.json'), 'utf8'));
const R1 = rec[0].replacement, a = R1.indexOf('globalThis.__cmp2R='), b = R1.lastIndexOf('))(q,L):null;');
const shipped = R1.slice(a + 'globalThis.__cmp2R='.length, b);
const mut = fs.readFileSync(path.join(D, 'scratch', 'factory-mut.js'), 'utf8');
const quiet = console.info; let infoLines = []; console.info = m => infoLines.push(String(m));
const out = []; const say = s => { out.push(s); quiet(s); };
const effFile = (n, ported) => path.join(D, 'scratch', 'eff', n.replace(/\//g, '_') + (ported ? '.ported' : '') + '.class');
function mkQ(opts) {
  return {
    getResourceBytes(n) {
      const nm = n.replace(/\.class$/, '');
      if (opts.present && opts.present.includes(nm)) return new Uint8Array([0xca, 0xfe, 0xba, 0xbe]);
      if (opts.missing && opts.missing.includes(nm)) return null;
      const f = effFile(nm, opts.ported && nm.endsWith('PolydiumMixinPlugin'));
      if (!fs.existsSync(f)) return null;
      const u = new Uint8Array(fs.readFileSync(f));
      if (opts.flip === nm) u[u.length >> 1] ^= 1;
      return u;
    },
    getStatic(c, f, d) { if (opts.flagThrows) throw new Error('no'); return opts.flag; }
  };
}
const mk = txt => (0, eval)(txt);
// (1) SHA-256
{ const f = mk(shipped); let bad = 0, n = 0; const src = shipped; const Hs = src.slice(src.indexOf('function H('), src.indexOf('function B('));
  const Ks = src.slice(src.indexOf('K=['), src.indexOf('];', src.indexOf('K=[')) + 1); const H = (0, eval)('(function(){var ' + Ks + ';return ' + Hs.replace(/^function H/, 'function') + '})()');
  for (const len of [0, 1, 3, 55, 56, 57, 63, 64, 65, 119, 120, 127, 128, 129, 1000, 4149, 75078, 100000]) for (let r = 0; r < 3; r++) { const u = crypto.randomBytes(len); n++; if (H(new Uint8Array(u)) !== crypto.createHash('sha256').update(u).digest('hex')) bad++; }
  say(`sha256: ${n} buffers, ${bad} differ from Node crypto`); }
const RULES = JSON.parse(fs.readFileSync(path.join(D, 'logs', 'rules.json'), 'utf8'));
// (2) identity checks
for (const P of Object.keys(RULES)) {
  const cases = [['match', {}], ['match, Polydium ported-only bytes', { ported: true }]];
  for (const n of Object.keys(RULES[P].cls)) { cases.push(['one byte flipped in ' + n, { flip: n }]); cases.push(['missing ' + n, { missing: [n] }]); }
  for (const n of RULES[P].absent) cases.push(['present ' + n, { present: [n] }]);
  for (const [nm, o] of cases) { o.flag = false; const r = mk(shipped)(mkQ(o), P); say(`identity ${P} | ${nm}: ${r ? 'rule ON' : 'rule off'}`); }
  const r2 = mk(shipped)(mkQ({ flag: false }), 'org/example/NotAnalyzed'); if (r2) say('NOT-ANALYZED PLUGIN GOT A RULE');
}
// (3)/(4) agreement with the walker
const CFG2P = { 'mixins.polydium.json': 'org/polyfrost/polydium/mixin/PolydiumMixinPlugin', 'modernfix-common.mixins.json': 'org/embeddedt/modernfix/core/ModernFixMixinPlugin',
  'modernfix-fabric.mixins.json': 'org/embeddedt/modernfix/core/ModernFixMixinPlugin', 'spark.mixins.json': 'me/lucko/spark/fabric/plugin/FabricSparkMixinPlugin',
  'mixins.crashpatch.json': 'org/polyfrost/crashpatch/plugin/MixinPlugin', 'c2me-opts-allocs.mixins.json': 'com/ishland/c2me/opts/allocs/MixinPlugin' };
const W = { false: JSON.parse(fs.readFileSync(path.join(D, 'logs', 'verdicts-org_polyfrost_polydium_mixin_PolydiumMixinPlugin-ffalse.json'), 'utf8')),
            true: JSON.parse(fs.readFileSync(path.join(D, 'logs', 'verdicts-org_polyfrost_polydium_mixin_PolydiumMixinPlugin-ftrue.json'), 'utf8')) };
function check(txt, label, flagMode) {
  let unsafe = 0, agree = 0, ruleInert = 0, walkInert = 0, total = 0, ex = [];
  for (const [cfg, P] of Object.entries(CFG2P)) {
    const fl = flagMode === 'throws' ? true : flagMode;
    const rule = mk(txt)(mkQ(flagMode === 'throws' ? { flagThrows: true } : { flag: flagMode }), P);
    if (!rule) { say(`${label}: no rule for ${P}`); continue; }
    for (const [M, v] of Object.entries(W[String(fl)][cfg])) {
      total++; const wi = v === 'inert', ri = rule(M); if (wi) walkInert++; if (ri) ruleInert++;
      if (ri && !wi) { unsafe++; if (ex.length < 3) ex.push(M); } else if (ri === wi) agree++;
    }
    // synthetic names: every test string appended to a plain name must make the rule say "acts"
    const r = RULES[P]; for (const s of r.ends) { total++; if (rule('com.example.mixin.X' + s)) { unsafe++; ex.push('synthetic ' + s); } }
    for (const s of r.eq) { total++; if (rule(s)) { unsafe++; ex.push('synthetic ' + s); } }
    if (r.flag && fl) { total++; if (rule(r.flag[2] + 'Anything')) { unsafe++; ex.push('synthetic flag prefix'); } }
  }
  say(`${label} flag=${flagMode}: names ${total}, rule inert ${ruleInert}, walker inert ${walkInert}, agree ${agree}, UNSAFE (rule inert where walker found an effect) ${unsafe}${ex.length ? ' e.g. ' + ex.join(', ') : ''}`);
  return unsafe;
}
let u = 0;
for (const m of [false, true, 'throws']) u += check(shipped, 'shipped rule', m);
let um = 0; for (const m of [false, true]) um += check(mut, 'MUTANT rule (dropped .MixinEtfSubmitDataPool)', m);
say(`result: shipped unsafe ${u}; mutant unsafe ${um} (${um > 0 ? 'caught' : 'NOT caught'})`);
say('console lines from the rule: ' + infoLines.length + '; first: ' + (infoLines[0] || ''));
fs.writeFileSync(path.join(D, 'logs', 'h650.txt'), out.join('\n') + '\n');
