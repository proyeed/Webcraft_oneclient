// L1: load the built beta.93 translator as a CommonJS module and list exported functions whose body is the class parser.
"use strict";
const fs = require("fs"), path = require("path");
const file = process.argv[2];
const m = { exports: {} };
const src = fs.readFileSync(file, "utf8");
const fn = new Function("module", "exports", "window", "globalThis_", src);
fn(m, m.exports, undefined);
const le = m.exports;
const out = [];
const walk = (o, p, d) => {
  if (!o || d > 2) return;
  for (const k of Object.keys(o)) {
    let v; try { v = o[k]; } catch (e) { continue; }
    if (typeof v === "function") { const s = Function.prototype.toString.call(v).slice(0, 60); if (/let ue=oe\(e\),t=null,ce=0/.test(s) || /^function \w+\(e\)\{let ue=oe/.test(s)) out.push(p + k + " -> " + s); }
    else if (v && typeof v === "object") walk(v, p + k + ".", d + 1);
  }
};
console.log("export type:", typeof le, Object.keys(le).length, "keys");
walk(le, "", 0);
console.log(out.length ? out.join("\n") : "no exported class parser");
