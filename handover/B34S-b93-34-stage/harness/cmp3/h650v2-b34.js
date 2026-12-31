// B34S copy of CMP3 tools\h650v2.js: rule text from argv[2] (combined translator), output to argv[3]; CMP3 scratch/CMP2 data read-only.
// CMP2 harness for recipe 650's rule: takes the rule factory text out of the recipe JSON (exactly what ships) and checks
// (1) its SHA-256 against Node crypto, (2) plugin identity checks (matching bytes, one flipped byte, missing class,
// a class that must be absent), (3) for every mixin of the 5 analyzed configs and both values of Polydium's flag:
// rule says "inert" only where the bytecode walker proved preApply/postApply do nothing (and how often they agree),
// (4) the same for a mutant rule (one Polydium test dropped), which must be caught.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const C = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\CMP3-cache-gaps', D = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\CMP2-warm-weave'; // CMP3: CMP2's walker data read-only
// B34S: the rule is cut from the COMBINED b93-34s translator (argv[2]), not the recipe JSON; must appear exactly once.
const TR = fs.readFileSync(process.argv[2], 'utf8'); if (TR.split('globalThis.__cmp2R=').length !== 2) throw new Error('rule not x1 in translator');
const R1 = TR.slice(TR.indexOf('globalThis.__cmp2R='), TR.indexOf('))(q,L):null;', TR.indexOf('globalThis.__cmp2R=')) + 13), a = R1.indexOf('globalThis.__cmp2R='), b = R1.lastIndexOf('))(q,L):null;');
const shipped = R1.slice(a + 'globalThis.__cmp2R='.length, b);
const mut = fs.readFileSync(path.join(C, 'scratch', 'factory-mut.js'), 'utf8');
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
// CMP3 (R2 point I1): SODIUM_PREFIXED_WRITER is not in the weave-cache key. A target freed on a start that saw flag f1 is
// served from the cache on a later start that may see flag f2. So a rule is safe only if every name it calls inert at
// save time f1 is walker-inert under EVERY f2. Checked for the shipped v2 rule and for mutants that ignore that.
function crossCheck(txt, label) {
  let unsafe = 0, ex = [], tot = 0;
  for (const f1 of [false, true, 'throws']) for (const [cfg, P] of Object.entries(CFG2P)) {
    const rule = mk(txt)(mkQ(f1 === 'throws' ? { flagThrows: true } : { flag: f1 }), P); if (!rule) continue;
    const names = new Set([...Object.keys(W.false[cfg]), ...Object.keys(W.true[cfg])]);
    for (const M of names) { tot++; if (!rule(M)) continue;
      const bad = [false, true].filter(f2 => W[String(f2)][cfg][M] !== 'inert');
      if (bad.length) { unsafe++; if (ex.length < 3) ex.push(M + ' (saved flag ' + f1 + ', acts at flag ' + bad.join('/') + ')'); } }
    if (RULES[P].flag && rule(RULES[P].flag[2] + 'Anything')) { unsafe++; ex.push('synthetic prefix at saved flag ' + f1); }
  }
  say(label + ' cross-flag (saved f1 in {false,true,throws}, served at any f2): checks ' + tot + ', UNSAFE ' + unsafe + (ex.length ? ' e.g. ' + ex.join('; ') : ''));
  return unsafe;
}
const xs = crossCheck(shipped, 'v2 shipped rule');
const m650 = crossCheck(fs.readFileSync(path.join(C, 'scratch', 'factory-650.js'), 'utf8'), "MUTANT = CMP2's 650 rule (flag read live, not keyed)");
const mnp = crossCheck(fs.readFileSync(path.join(C, 'scratch', 'factory-noprefix.js'), 'utf8'), 'MUTANT (prefix test dropped, flag ignored)');
say('result cross-flag: v2 unsafe ' + xs + '; 650-live-flag mutant ' + (m650 > 0 ? 'caught' : 'NOT caught') + ' (' + m650 + '); no-prefix mutant ' + (mnp > 0 ? 'caught' : 'NOT caught') + ' (' + mnp + ')');
fs.writeFileSync(process.argv[3], out.join('\n') + '\n');
