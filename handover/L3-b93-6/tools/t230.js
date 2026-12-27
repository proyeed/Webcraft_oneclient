// L3 offline check of recipe 230 on the real built text (L2\dumpP = plain b93 + S7 + L2, before 230).
// 1) applies 230's two entries to that translator in memory (exact, count 1 each), writes it to L3\replay\t230-translator.js
// 2) A4's per-object run function, cut from the patched text and run with a stand-in field-init body:
//    - class not woven by 097: runs once per object, second call no-op (A4's own guard), as before
//    - class woven by 097 (map entry 097 now writes): A4 does not run it; the woven ctor does (once)
//    - another mixin on the same class that is not in the woven set: still runs
// 3) the 097 hand-over writes the map entry: L1's replay097.js is run on the patched file (prints the map).
"use strict";
const fs = require("fs"), path = require("path"), cp = require("child_process");
const L3 = path.resolve(__dirname, ".."), H = path.resolve(L3, "..");
const rec = JSON.parse(fs.readFileSync(path.join(L3, "recipes", "230-L3-early-field-inits-once.json"), "utf8"));
let src = fs.readFileSync(path.join(H, "L2-early-ctor-plain", "dumpP", "jvm_js_translator.js.js"), "utf8");
let fails = 0; const ok = (c, s) => { console.log((c ? "PASS " : "FAIL ") + s); if (!c) fails++; };
for (const r of rec) { const n = src.split(r.anchor).length - 1; ok(n === 1, `${r.id}: anchor found x${n}`); src = src.replace(r.anchor, r.replacement); }
fs.mkdirSync(path.join(L3, "replay"), { recursive: true });
const out = path.join(L3, "replay", "t230-translator.js"); fs.writeFileSync(out, src);
try { new Function(src); ok(true, "patched translator parses"); } catch (e) { ok(false, "parse: " + e.message); }
// cut A4's run function: from `const key="__mxInit_"+mx,run=` to the `};` that closes it
const i = src.indexOf('const key="__mxInit_"+mx,run=function(e,o){'), j = src.indexOf("}}}};", i) + 5;
const runSrc = src.slice(i, j);
const make = (t, mx, fn) => { let run; eval(runSrc.replace("const key", "var key").replace(",run=", ";run=")); return run; };
const infos = []; const ci = console.info; console.info = s => infos.push(String(s));
let n1 = 0, n2 = 0;
delete globalThis.__wcE10Woven;
const rA = make("a/NotWoven", "m/Ext", () => n1++), o1 = {};
rA(null, o1); rA(null, o1);
globalThis.__wcE10Woven = new Map([["a/Woven", new Set(["m/WovenExt"])]]);
const rB = make("a/Woven", "m/WovenExt", () => n2++), o2 = {};
rB(null, o2); rB(null, o2);
let n3 = 0; const rC = make("a/Woven", "m/OtherExt", () => n3++), o3 = {}; rC(null, o3);
console.info = ci;
ok(n1 === 1, "class not woven by 097: A4 runs the initializer once per object (" + n1 + ")");
ok(n2 === 0, "class woven by 097: A4 leaves it to the woven constructor (" + n2 + " runs here)");
ok(n3 === 1, "a mixin not in the woven set still runs through A4 (" + n3 + ")");
ok(infos.length === 1 && infos[0].startsWith("[L3-230] a/Woven"), "one [L3-230] line: " + infos[0]);
// 3) 097 writes the map entry on hand-over
const r = cp.spawnSync(process.execPath, [path.join(H, "L1-lithium-blockinfo", "tools", "replay097.js"), out, "plain+L2+230", "--as-built"], { env: process.env, encoding: "utf8" });
const tail = r.stdout + r.stderr; console.log(tail.trim().split("\n").map(s => "  | " + s).join("\n"));
ok(r.status === 0 && /ALL PASS/.test(tail), "L1 replay097 on the patched file: ALL PASS");
console.log(fails ? "FAILED " + fails : "ALL PASS");
process.exit(fails ? 1 : 0);
