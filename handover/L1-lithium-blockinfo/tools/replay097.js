// L1 offline replay, part 2 (Webcraft's own JS): recipe 097's block as it sits in a built beta.93 translator, run with
// the translator's real class parser (its `parseClass` export, minified `cn`) on real class bytes:
//   Lithium 0.25.3 PathfindingContextMixin.class + PathfindingContextAccessor.class (from the jar, via E10),
//   PathfindingContext.class as Webcraft's engine holds it (webcraft-A\engine-all),
//   and, as Mixin's transform output, replay\woven-PathfindingContext.class from L1Replay.java.
// The engine, the runtime and Mixin's transform call are stand-ins that record what the block asks of them.
// usage: replay097.js <translator.js> <label> [--as-built]
//   --as-built: hand the block what the built page hands it: the call's own third argument resolved the way the
//   translator's scope resolves it. In b93-3-lithium that is the translator's module parameter `sn` = window.
"use strict";
const fs = require("fs"), path = require("path");
const [file, label, mode] = process.argv.slice(2);
const L1 = path.resolve(__dirname, "..");
const src = fs.readFileSync(file, "utf8");
const m = { exports: {} };
const fakeWindow = { __l1: "window stand-in (the translator's module parameter)" };
new Function("module", "exports", "window", src)(m, m.exports, fakeWindow);
const parseClass = m.exports.parseClass;
// the block and its call arguments, cut from the built text
const i = src.indexOf("((V,q,parse)=>{"), end = src.indexOf("})(D,ee,", i);
const blockSrc = src.slice(i + 1, end + 1), arg3 = src.slice(end + 8, src.indexOf(")", end + 8));
const install = eval("(" + blockSrc + ")");
// what the third argument resolves to: module-level `cn` is parseClass; module parameter `sn` is the window object
const resolved = { cn: parseClass, sn: fakeWindow }[arg3];
const parse = mode === "--as-built" ? resolved : parseClass;
const rd = p => new Uint8Array(fs.readFileSync(p));
const E10 = path.resolve(L1, "..", "..", "E-tools", "e10");
const T = "net/minecraft/world/level/pathfinder/PathfindingContext";
const K = "<init>(Lnet/minecraft/world/level/CollisionGetter;Lnet/minecraft/world/entity/Mob;)V";
const MX = "net/caffeinemc/mods/lithium/mixin/ai/pathing/PathfindingContextMixin";
const AC = "net/caffeinemc/mods/lithium/mixin/ai/pathing/PathfindingContextAccessor";
const plain = rd(path.join(L1, "replay", "plain-PathfindingContext.class"));
const woven = rd(path.join(L1, "replay", "woven-PathfindingContext.class"));
const mixBytes = { [MX]: rd(path.join(E10, "PathfindingContextMixin.class")), [AC]: rd(path.join(E10, "PathfindingContextAccessor.class")) };
// the engine's class: defined before Mixin armed, so its method defs are Mojang's (parsed from the plain bytes)
const pp = parseClass(plain), def = { name: T, methodDefs: {}, methods: {}, fields: {}, instanceFieldDefs: (pp.fields || []).filter(f => !(f.accessFlags & 8)) };
for (const x of pp.methods) { def.methodDefs[x.name + x.descriptor] = x; def.methods[x.name + x.descriptor] = "engine-stub " + x.name; }
const redirected = [], added = [], logs = [], warns = [];
const E = { isTable: t => t === T, classBytes: t => t === T ? plain : null, officialBytes: () => null,
  mixins: { whole: [], unhooked: [], placed: [], left: [], bytecodeOnly: {} }, redirect: (t, keys) => { redirected.push([t, keys]); return keys.length; } };
const q = { _engine: E, isAuthProtectedClass: () => false, _resolveClassNoInit: t => t === T ? def : null,
  compileMethod: (s, md) => { const f = () => md.name; f.md = md; return f; }, addMethod: (t, n, d) => { added.push(n + d); return true; },
  addField: (t, f) => { added.push("field " + f.name); return true; }, _invalidateCaches: () => {} };
let transforms = 0;
const V = { targets: [T], mixinsTargeting: t => t === T ? [MX, AC] : [], classBytes: mx => mixBytes[mx] || null,
  transform: (t, raw) => { transforms++; return t === T ? woven : raw; } };
const ci = console.info, cw = console.warn, si = global.setInterval;
console.info = s => logs.push(String(s)); console.warn = s => warns.push(String(s)); global.setInterval = () => 0;
install(V, q, parse);
console.info = ci; console.warn = cw; global.setInterval = si;
let fails = 0; const ok = (c, s) => { console.log((c ? "PASS " : "FAIL ") + s); if (!c) fails++; };
console.log(`== ${label}: call is (D,ee,${arg3}); third argument handed in: ${parse === parseClass ? "the translator's parseClass" : typeof parse === "object" ? "an object (" + (parse && parse.__l1) + ")" : typeof parse}`);
// the annotation shape the real parser gives for Lithium's handler, which the block's ctorMixin test reads
const mxp = parseClass(mixBytes[MX]);
const h = mxp.methods.find(x => x.name === "getWorldIfNonNull"), an = (h.annotations || [])[0];
console.log("  real parser, Lithium handler annotation: type=" + (an && an.type) + " values.method=" + JSON.stringify(an && an.values && an.values.method));
console.log("  Mixin transform calls: " + transforms + "; redirect calls: " + JSON.stringify(redirected));
console.log("  added: " + JSON.stringify(added));
console.log("  info: " + JSON.stringify(logs));
console.log("  warn: " + JSON.stringify(warns));
if (globalThis.__wcE10Woven) console.log("  __wcE10Woven (L3 230): " + JSON.stringify([...globalThis.__wcE10Woven].map(([k, v]) => [k, [...v]])));
const wovenCtor = def.methodDefs[K], wp = parseClass(woven).methods.find(x => x.name + x.descriptor === K);
if (parse !== parseClass) {
  ok(redirected.length === 0 && logs.length === 0 && transforms === 0, "nothing woven, nothing logged (the silent no-op seen in every Lithium build)");
  ok(def.methodDefs[K] === pp.methods.find(x => x.name + x.descriptor === K), "PathfindingContext keeps Mojang's constructor, which throws for a null mob");
} else {
  ok(transforms === 1, "Mixin's transform is asked for PathfindingContext once");
  ok(redirected.length === 1 && redirected[0][0] === T && redirected[0][1].join() === K, "engine hook handed over: redirect(PathfindingContext, [" + K + "])");
  ok(wovenCtor && wp && Buffer.compare(Buffer.from(wovenCtor.code.bytes), Buffer.from(wp.code.bytes)) === 0, "PathfindingContext's constructor def is now the woven body (" + (wp && wp.code.bytes.length) + " code bytes, Mojang's has " + pp.methods.find(x => x.name + x.descriptor === K).code.bytes.length + ")");
  ok(added.some(x => x.startsWith("wrapOperation$zzz000$lithium$getWorldIfNonNull")) && added.some(x => x.startsWith("wrapOperation$zzz000$lithium$getBlockPosIfNonNull")), "both Lithium handlers added to the class");
  ok(!(K in def.methods), "stale engine stub for the constructor dropped from the method table");
  ok(logs.some(s => s.startsWith("[E-010] " + T)), "the [E-010] line is printed");
  // second pass (the 10 s re-check): nothing new
  const before = redirected.length; console.info = () => {}; install(V, Object.assign(Object.create(q), { __e10: 0 }), parse); console.info = ci;
  ok(redirected.length === before, "a second install pass finds the constructor already woven and does nothing");
}
console.log(fails ? "FAILED " + fails : "ALL PASS");
process.exit(fails ? 1 : 0);
