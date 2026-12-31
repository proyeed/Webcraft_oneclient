// SPL1 JS check of FB4's dormant rule (recipe 625) on a combined translator.
// Cuts the translator's own dormant code verbatim (regexes Fa/Va/Ba, rule tables Ra/Pa/Wa, Ga = scan,
// Ka = solely-fabric incl. md._callSites) out of the given jvm_js_translator.js and evaluates the park decision
// the translator's hooked-method wrapper makes:  rule = Ra.get(cls.name+"."+nameDesc); parked = Ka(cls, md, rule.m).
// It runs on FB4's woven ModelManager classes (H\FB4-modelmanager-port\work\h\*-out.class).
// Own code (not from the translator): the class-file reader and Nl (instruction start offsets + end) / Tl (u16).
// usage: KiroCrew.exe fb4dormant.js <jvm_js_translator.js> <base-out.class> <good-out.class> [--mutant]
const fs = require("fs");
const [trPath, baseCls, goodCls] = process.argv.slice(2);
const mutant = process.argv.includes("--mutant");
let src = fs.readFileSync(trPath, "utf8");

const R625 = JSON.parse(fs.readFileSync(String.raw`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B33S-b93-33-stage\r625\625-FB4-dormant-web263reload.json`, "utf8"))[0];
const count = (s, x) => s.split(x).length - 1;
console.log("translator:", trPath);
console.log("r625 replacement (web263Reload rule) count:", count(src, R625.replacement), " anchor (old reload rule) count:", count(src, R625.anchor));
if (mutant) { src = src.replace(R625.replacement, R625.anchor); console.log("MUTANT: 625 reverted in memory -> replacement", count(src, R625.replacement), "anchor", count(src, R625.anchor)); }

const a = src.indexOf("let Fa=/^(?:handler|redirect|");
const b = src.indexOf("function $a(", a);
if (a < 0 || b < 0 || src.indexOf("let Fa=/^(?:handler|redirect|", a + 1) >= 0) throw new Error("dormant block not found exactly once");
const chunk = src.slice(a, b);
const api = new Function("Nl", "Tl", "var sn;" + chunk + ";return {Fa,Va,Ba,Ra,Pa,Wa,Ga,Ka};");

function u2(b, o) { return (b[o] << 8) | b[o + 1]; }
function s4(b, o) { return (b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]; }
function Nl(c) { // instruction start offsets, plus the code length as a terminal entry (Ga loops e+1<r.length)
  const out = []; let i = 0;
  while (i < c.length) {
    out.push(i); const op = c[i];
    if (op === 0xaa) { let p = (i + 4) & ~3; const lo = s4(c, p + 4), hi = s4(c, p + 8); i = p + 12 + 4 * (hi - lo + 1); }
    else if (op === 0xab) { let p = (i + 4) & ~3; const n = s4(c, p + 4); i = p + 8 + 8 * n; }
    else if (op === 0xc4) i += c[i + 1] === 0x84 ? 6 : 4;
    else i += LEN(op);
  }
  if (i !== c.length) return null;
  out.push(c.length); return out;
}
function LEN(op) {
  if (op === 0x10 || op === 0x12 || (op >= 0x15 && op <= 0x19) || (op >= 0x36 && op <= 0x3a) || op === 0xa9 || op === 0xbc) return 2;
  if (op === 0x11 || op === 0x13 || op === 0x14 || op === 0x84 || (op >= 0x99 && op <= 0xa8) || (op >= 0xb2 && op <= 0xb8) || op === 0xbb || op === 0xbd || op === 0xc0 || op === 0xc1 || op === 0xc6 || op === 0xc7) return 3;
  if (op === 0xc5) return 4;
  if (op === 0xb9 || op === 0xba || op === 0xc8 || op === 0xc9) return 5;
  return 1;
}
function readClass(p) {
  const b = fs.readFileSync(p); let o = 8; const n = u2(b, o); o += 2; const raw = [];
  for (let i = 1; i < n; i++) {
    const tag = b[o]; raw[i] = { tag, o: o + 1 };
    switch (tag) {
      case 1: o += 3 + u2(b, o + 1); break;
      case 3: case 4: case 9: case 10: case 11: case 12: case 17: case 18: o += 5; break;
      case 5: case 6: o += 9; i++; break;
      case 7: case 8: case 16: case 19: case 20: o += 3; break;
      case 15: o += 4; break;
      default: throw new Error("cp tag " + tag);
    }
  }
  const utf = (i) => b.toString("utf8", raw[i].o + 2, raw[i].o + 2 + u2(b, raw[i].o));
  const cls = (i) => utf(u2(b, raw[i].o));
  const cp = [];
  for (let i = 1; i < n; i++) if (raw[i] && (raw[i].tag === 9 || raw[i].tag === 10 || raw[i].tag === 11)) {
    const nt = raw[u2(b, raw[i].o + 2)].o; cp[i] = { owner: cls(u2(b, raw[i].o)), name: utf(u2(b, nt)), desc: utf(u2(b, nt + 2)) };
  }
  const name = cls(u2(b, o + 2)); o += 6; o += 2 + 2 * u2(b, o);
  const skipMembers = (want) => { const m = {}; const c = u2(b, o); o += 2;
    for (let k = 0; k < c; k++) { const nm = utf(u2(b, o + 2)) + utf(u2(b, o + 4)); let ac = u2(b, o + 6); o += 8; const md = {};
      for (let q = 0; q < ac; q++) { const an = utf(u2(b, o)), len = s4(b, o + 2) >>> 0; if (want && an === "Code") { const cl = s4(b, o + 10) >>> 0; md.code = { bytes: b.subarray(o + 14, o + 14 + cl) }; } o += 6 + len; }
      m[nm] = md; } return m; };
  skipMembers(false); const methodDefs = skipMembers(true);
  return { name, cp, methodDefs };
}

const D = api(Nl, Tl);
function Tl(c, o) { return u2(c, o); }
const MM = "net/minecraft/client/resources/model/ModelManager";
const RELOAD = "reload(Lnet/minecraft/server/packs/resources/PreparableReloadListener$SharedState;Ljava/util/concurrent/Executor;Lnet/minecraft/server/packs/resources/PreparableReloadListener$PreparationBarrier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;";
const W263 = "web263Reload(Lnet/minecraft/server/packs/resources/PreparableReloadListener$SharedState;Ljava/util/concurrent/Executor;Ljava/util/concurrent/CompletableFuture;Lnet/minecraft/server/packs/resources/PreparableReloadListener$PreparationBarrier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;";
console.log("Ra rows:", D.Ra.size, " model_loading rows:", [...D.Ra.values()].filter((v) => [].concat(v.g).includes("model_loading")).length);
for (const k of [RELOAD, W263]) { const r = D.Ra.get(MM + "." + k); console.log("Ra[" + k.slice(0, k.indexOf("(")) + "] =", r ? JSON.stringify(r) : "absent", " Wa:", D.Wa.has(MM + "." + k)); }
console.log("Pa[ModelManager] =", D.Pa.has(MM) ? JSON.stringify(D.Pa.get(MM)) : "absent");

function evalCls(label, p, keys) {
  const c = readClass(p); const res = {};
  for (const k of keys) {
    const md = c.methodDefs[k]; if (!md) { console.log(label, k, "method missing"); continue; }
    const scan = D.Ga(c, md, ["fabric-model-loading-api-v1"]);
    const rule = D.Ra.get(c.name + "." + k);
    const parked = rule ? D.Ka(c, md, rule.m) === true : false;
    res[k.slice(0, k.indexOf("("))] = { scan, rule: !!rule, parked };
    console.log(label + " " + k.slice(0, k.indexOf("(")) + ": Ga handler calls=" + scan + " rule=" + (rule ? JSON.stringify(rule.g) : "none") + " -> " + (parked ? "PARKED (woken with " + rule.g + ")" : "always woven"));
  }
  return res;
}
const base = evalCls("base (fallback)", baseCls, [RELOAD]);
const good = evalCls("good (FB4)     ", goodCls, [RELOAD, W263]);
// FB4's intended outcome (HANDOVER sec. 4): reload always woven (onHeadReload runs), web263Reload parked with model_loading,
// and the Java copy's handler counts (base reload 7; good reload 1, web263Reload 6).
const checks = [
  ["base reload scan=7 (Java copy: calls=7)", base.reload && base.reload.scan === 7],
  ["good reload scan=1 (Java copy: calls=1)", good.reload && good.reload.scan === 1],
  ["good web263Reload scan=6 (Java copy: calls=6)", good.web263Reload && good.web263Reload.scan === 6],
  ["good reload always woven (no rule)", good.reload && !good.reload.rule && !good.reload.parked],
  ["good web263Reload parked with model_loading", good.web263Reload && good.web263Reload.parked && JSON.stringify(D.Ra.get(MM + "." + W263).g) === '"model_loading"'],
];
let fail = 0; for (const [n, ok] of checks) { console.log((ok ? "PASS " : "FAIL ") + n); if (!ok) fail++; }
console.log("fb4dormant: " + (checks.length - fail) + " pass, " + fail + " fail");
process.exitCode = fail ? 1 : 0;
