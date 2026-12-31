// HOOK2 offline harness for recipe 710. It runs the translator's own dormant-trigger code (the minified
// engineFabricDormant IIFE, cut verbatim out of the given jvm_js_translator.js) against a mock engine whose
// watchCall / preWatch / postWatch / wakeDormant follow the real ones (b88 source lines 81329-81350, 81494-81575),
// and the translator's own DORMANT rules (parsed from the same file) for the parked rows.
// usage: KiroCrew.exe h710.mjs <jvm_js_translator.js> [--expect-fail] [--mutants]
import fs from "node:fs";

const file = process.argv[2];
const expectFail = process.argv.includes("--expect-fail");
const doMutants = process.argv.includes("--mutants");
const src0 = fs.readFileSync(file, "utf8");

const START = '((f,g)=>{if(g&&"function"==typeof g.watchCall&&g.mixins&&0!==g.mixins.dormant.length){';
const INDIGO = "net/fabricmc/fabric/impl/client/indigo/renderer/IndigoRenderer";
const ROWS = {
  8: "net/minecraft/client/renderer/extract/LevelExtractor.extractBlockOutline(",
  11: "net/minecraft/client/renderer/LevelRenderer.frameHasAlwaysOnTopGizmos()Z",
  12: "net/minecraft/client/renderer/LevelRenderer.submitBlockOutline(",
  15: "net/minecraft/client/renderer/block/ModelBlockRenderer.computeTintColor(",
  16: "net/minecraft/client/renderer/LevelRenderer.submitBlockDestroyAnimation(",
  17: "net/minecraft/client/renderer/feature/MovingBlockFeatureRenderer.buildGroup(",
  18: "net/minecraft/client/resources/model/SimpleModelWrapper.bake(",
};

function cutIife(s) {
  const a = s.indexOf(START);
  if (a < 0 || s.indexOf(START, a + 1) >= 0) throw new Error("trigger IIFE start not found exactly once");
  let i = a + 1, depth = 0, q = null; // from "(f,g)=>{"
  const b = s.indexOf("{", i);
  for (i = b; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === "\\") i++; else if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === "`") { q = c; continue; }
    if (c === "{") depth++;
    else if (c === "}" && --depth === 0) return s.slice(a + 1, i + 1);
  }
  throw new Error("unbalanced trigger IIFE");
}

function parseRules(s) {
  const re = /\["(net\/minecraft\/[^"]+)",\{g:("[^"]+"|\[[^\]]+\]),m:/g, out = new Map();
  let m;
  while ((m = re.exec(s))) { const g = JSON.parse(m[2]); out.set(m[1], Array.isArray(g) ? g : [g]); }
  return out;
}

function makeWorld(s) {
  const rules = parseRules(s);
  const rowKey = {}, rowGroups = {};
  for (const [n, p] of Object.entries(ROWS)) {
    const ks = [...rules.keys()].filter((k) => k.startsWith(p));
    if (ks.length !== 1) throw new Error("row " + n + " rule keys " + ks.length);
    rowKey[n] = ks[0]; rowGroups[n] = rules.get(ks[0]);
  }
  // Mock engine: park every listed row (all are parked on the client page per HOOK1), then run the real triggers.
  const awake = new Set(), byGroup = new Map(), parked = new Map(), wakeCalls = [];
  for (const n of Object.keys(rowKey)) {
    const e = { n: +n, woken: false };
    parked.set(+n, e);
    for (const g of rowGroups[n]) { if (!byGroup.has(g)) byGroup.set(g, []); byGroup.get(g).push(e); }
  }
  const watched = new Map(), pre = new Map(), post = new Map();
  const g = {
    mixins: { dormant: [...Object.values(rowKey)], woken: [] },
    wakeDormant(group) {
      wakeCalls.push(group);
      if (awake.has(group)) return 0;
      awake.add(group);
      const l = byGroup.get(group) || []; byGroup.delete(group);
      let n = 0;
      for (const e of l) if (!e.woken) { e.woken = true; g.mixins.woken.push(rowKey[e.n]); n++; }
      return n;
    },
    watchCall(cls, key, cb, once) { const f = cls + "." + key; if (watched.has(f)) return false; watched.set(f, { cb, once }); return true; },
    preWatch(cls, key, cb) { const f = cls + "." + key; (pre.get(f) || pre.set(f, []).get(f)).push(cb); return true; },
    postWatch(cls, key, cb) { const f = cls + "." + key; (post.get(f) || post.set(f, []).get(f)).push(cb); return true; },
  };
  const rt = {
    _classExists: () => true,
    getField: (o, cls, name) => o[name],
    invokeVirtual: (o) => String(o),
  };
  // Same contract as the real watchCall wrapper: done=cb(r,args); once||done drops the watch; the original then runs.
  const call = (cls, key, args) => {
    const f = cls + "." + key, w = watched.get(f);
    (pre.get(f) || []).forEach((cb) => cb(rt, args));
    if (w) { const done = w.cb(rt, args); if (w.once === true || done === true) watched.delete(f); }
    (post.get(f) || []).forEach((cb) => cb(rt, args, undefined));
  };
  const fn = new Function("tc", "xc", "return (" + cutIife(s) + ");")(Array.isArray, []);
  fn(rt, g);
  const isWoken = (n) => parked.get(n).woken;
  return { call, isWoken, wakeCalls, watched, rowGroups, frameEnd: () => call("net/minecraft/client/Minecraft", "runTick(Z)V", [{}, 1]) };
}

const RM = ["net/fabricmc/fabric/impl/client/renderer/RendererManager", "registerRenderer(Lnet/fabricmc/fabric/api/client/renderer/v1/Renderer;)V"];
const SNC = ["net/minecraft/client/renderer/SubmitNodeCollection", "submitGizmoPrimitives(Lnet/minecraft/client/renderer/gizmos/DrawableGizmoPrimitives$Group;Lnet/minecraft/client/renderer/state/level/CameraRenderState;Z)V"];
const DGP = ["net/minecraft/client/renderer/gizmos/DrawableGizmoPrimitives", "submit(Lnet/minecraft/client/renderer/SubmitNodeCollector;Lnet/minecraft/client/renderer/state/level/CameraRenderState;Z)V"];
const SRP = ["net/fabricmc/fabric/api/client/rendering/v1/SubmitRenderPhases", "lambda$static$13(Lnet/minecraft/client/renderer/SubmitNodeCollection;)Lnet/minecraft/client/renderer/feature/phase/FeatureRenderPhase;"];
const ABE = ["net/fabricmc/fabric/impl/base/event/ArrayBackedEvent", "register(Lnet/minecraft/resources/Identifier;Ljava/lang/Object;)V"];
const BCRI = "net/fabricmc/fabric/impl/client/rendering/BlockColorRegistryImpl";

const tests = {
  "T1 Indigo's registerRenderer wakes rows 8/16/17, row 18 stays parked": (s) => {
    const w = makeWorld(s);
    w.call(...RM, [{ __cls: INDIGO }]);
    return [w.isWoken(8) && w.isWoken(16) && w.isWoken(17) && !w.isWoken(18), "woken 8/16/17/18 = " + [8, 16, 17, 18].map(w.isWoken) + " calls " + w.wakeCalls];
  },
  "T2 another renderer wakes renderer_api and row 18": (s) => {
    const w = makeWorld(s);
    w.call(...RM, [{ __cls: "com/example/OtherRenderer" }]);
    return [w.isWoken(16) && w.isWoken(18), "calls " + w.wakeCalls];
  },
  "T3 MeshQuadCollection.<init> wakes row 18 (as before)": (s) => {
    const w = makeWorld(s);
    w.call("net/fabricmc/fabric/api/client/renderer/v1/model/MeshQuadCollection", "<init>(Lnet/fabricmc/fabric/api/client/renderer/v1/mesh/Mesh;)V", [{}, {}]);
    return [w.isWoken(18) && w.isWoken(17), "calls " + w.wakeCalls];
  },
  "T4 registerPlugin wakes model_loading + renderer_api + row 18 (as before)": (s) => {
    const w = makeWorld(s);
    w.call("net/fabricmc/fabric/impl/client/model/loading/ModelLoadingPluginManager", "registerPlugin(Lnet/fabricmc/fabric/api/client/model/loading/v1/ModelLoadingPlugin;)V", [{}]);
    return [w.isWoken(18) && w.wakeCalls.includes("model_loading"), "calls " + w.wakeCalls];
  },
  "T5 vanilla submitGizmoPrimitives(..,true) wakes row 11 at the frame end, not mid-frame": (s) => {
    const w = makeWorld(s);
    w.call(...SNC, [{}, {}, {}, 0]);
    const a = !w.isWoken(11);
    w.frameEnd();
    const b = !w.isWoken(11); // false path: never wakes
    w.call(...SNC, [{}, {}, {}, 1]);
    const c = !w.isWoken(11) && w.isWoken(12) === false; // still asleep mid-frame
    w.frameEnd();
    const d = w.isWoken(11) && w.isWoken(12);
    w.frameEnd();
    const n = w.wakeCalls.filter((x) => x === "level_render_events").length;
    return [a && b && c && d && n === 1, `false-path asleep ${a && b}, mid-frame asleep ${c}, after frame end ${d}, wakes ${n}`];
  },
  "T6 DrawableGizmoPrimitives.submit(..,true) of a non-empty set wakes at the frame end": (s) => {
    const w = makeWorld(s);
    w.call(...DGP, [{ isEmpty: 1 }, {}, {}, 1]); w.frameEnd();
    const a = !w.isWoken(11);
    w.call(...DGP, [{ isEmpty: 0 }, {}, {}, 0]); w.frameEnd();
    const b = !w.isWoken(11);
    w.call(...DGP, [{ isEmpty: 0 }, {}, {}, 1]);
    const c = !w.isWoken(11);
    w.frameEnd();
    return [a && b && c && w.isWoken(11), `empty asleep ${a}, false asleep ${b}, mid-frame asleep ${c}, after ${w.isWoken(11)}`];
  },
  "T7 Fabric ALWAYS_ON_TOP getter (lambda$static$13) is deferred to the frame end too": (s) => {
    const w = makeWorld(s);
    w.call(...SRP, [{}]);
    const c = !w.isWoken(11);
    w.frameEnd();
    return [c && w.isWoken(11) && !w.watched.has(SRP.join(".")), `mid-frame asleep ${c}, after ${w.isWoken(11)}`];
  },
  "T8 a LevelRenderEvents listener still wakes at once and the gizmo watches drop themselves": (s) => {
    const w = makeWorld(s);
    w.call(...ABE, [{ componentType: { _internalName: "net/fabricmc/fabric/api/client/rendering/v1/level/LevelRenderEvents$AfterTranslucent" } }, {}, {}]);
    const a = w.isWoken(11);
    w.call(...SNC, [{}, {}, {}, 0]);
    w.call(...DGP, [{ isEmpty: 0 }, {}, {}, 0]);
    w.frameEnd();
    const n = w.wakeCalls.filter((x) => x === "level_render_events").length;
    return [a && n === 1 && !w.watched.has(SNC.join(".")) && !w.watched.has(DGP.join(".")), `woken ${a}, wakes ${n}, SNC watch left ${w.watched.has(SNC.join("."))}`];
  },
  "T9 BlockColorRegistryImpl.register (both overloads) wakes block_tint": (s) => {
    let ok = true, msg = [];
    for (const k of ["register(Ljava/util/List;[Lnet/minecraft/world/level/block/Block;)V", "register(Lnet/fabricmc/fabric/api/client/rendering/v1/BlockTintsFactory;[Lnet/minecraft/world/level/block/Block;)V"]) {
      const w = makeWorld(s);
      w.call(BCRI, k, [{}, []]);
      ok = ok && w.isWoken(15); msg.push(w.isWoken(15));
    }
    return [ok, "impl overloads wake: " + msg];
  },
};

function suite(s, label, quiet) {
  let pass = 0, fail = 0;
  for (const [name, t] of Object.entries(tests)) {
    let r;
    try { r = t(s); } catch (x) { r = [false, "threw " + (x && x.message)]; }
    r[0] ? pass++ : fail++;
    if (!quiet) console.log((r[0] ? "PASS " : "FAIL ") + name + " | " + r[1]);
  }
  console.log(`${label}: ${pass} pass, ${fail} fail`);
  return fail;
}

let rc = 0;
const f0 = suite(src0, "suite on " + file);
if (expectFail ? f0 === 0 : f0 !== 0) rc = 1;

if (doMutants) {
  const muts = [
    ["M1 Indigo still excluded (entry d reverted)", `"${INDIGO}"===t.__cls?g.wakeDormant("renderer_api"):r("renderer_api"),!0)`, `"${INDIGO}"!==t.__cls&&(r("renderer_api"),!0))`],
    ["M2 Indigo wakes through r (row 18 would wake)", `"${INDIGO}"===t.__cls?g.wakeDormant("renderer_api"):r("renderer_api")`, `"${INDIGO}"===t.__cls?r("renderer_api"):r("renderer_api")`],
    ["M3 SimpleModelWrapper rules left in renderer_api (entries b+c reverted)", '"net/minecraft/client/resources/model/SimpleModelWrapper",{g:"renderer_api_mesh",', '"net/minecraft/client/resources/model/SimpleModelWrapper",{g:"renderer_api",', 'BlockStateModelPart;",{g:"renderer_api_mesh",', 'BlockStateModelPart;",{g:"renderer_api",'],
    ["M4 gizmo wake mid-frame (no deferral)", 'function(e,t){return!!__h2w||!!t[3]&&(__h2q=1,!0)}', 'function(e,t){return!!__h2w||!!t[3]&&(r("level_render_events"),!0)}'],
    ["M5 boolean argument ignored", 'function(e,t){return!!__h2w||!!t[3]&&(__h2q=1,!0)}', 'function(e,t){return!!__h2w||!0&&(__h2q=1,!0)}'],
    ["M6 no frame-end flush installed", 'g.preWatch("net/minecraft/client/Minecraft","runTick(Z)V",__h2f),g.preWatch("net/minecraft/client/Minecraft","tick()V",__h2f)', '0', '"function"==typeof g.postWatch&&g.postWatch("net/minecraft/client/Minecraft","runTick(Z)V",__h2f)', '0'],
    ["M7 DrawableGizmoPrimitives isEmpty check dropped", 'e.getField(t[0],"net/minecraft/client/renderer/gizmos/DrawableGizmoPrimitives","isEmpty","Z")', '!1'],
    ["M8 block-tint impl watches missing (entry f reverted)", 'e("net/fabricmc/fabric/impl/client/rendering/BlockColorRegistryImpl","register(Ljava/util/List;', 'e("net/fabricmc/fabric/impl/client/rendering/BlockColorRegistryImplX","register(Ljava/util/List;', 'e("net/fabricmc/fabric/impl/client/rendering/BlockColorRegistryImpl","register(Lnet/fabricmc', 'e("net/fabricmc/fabric/impl/client/rendering/BlockColorRegistryImplX","register(Lnet/fabricmc'],
  ];
  for (const [name, ...pairs] of muts) {
    let s = src0;
    for (let i = 0; i < pairs.length; i += 2) {
      const c = s.split(pairs[i]).length - 1;
      if (c !== 1) { console.log(`MUTANT ${name}: pattern ${i / 2} found ${c}x, cannot build`); rc = 1; s = null; break; }
      s = s.replace(pairs[i], pairs[i + 1]);
    }
    if (s === null) continue;
    const fm = suite(s, "  mutant " + name, true);
    console.log(fm > 0 ? `  CAUGHT ${name} (${fm} failing tests)` : `  NOT CAUGHT ${name}`);
    if (fm === 0) rc = 1;
  }
}
console.log("exit", rc);
process.exitCode = rc;
