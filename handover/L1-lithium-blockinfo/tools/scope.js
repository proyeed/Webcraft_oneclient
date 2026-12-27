// L1: which declaration of an identifier is visible at a given offset of a minified script.
// Usage: scope.js <file.js> <offset> <name> [<name>...]
// Rough lexer: skips strings, template literals, comments and regex literals, tracks { } ( ) [ ] nesting.
// For each brace block it records the offset it opened at. A declaration `function N(` / `var|let|const N` /
// `,N=` at depth d inside block B is "visible" at the offset when B is on the offset's open-block stack.
// shortcut: var/let/const inside nested blocks and function parameter lists are approximated, which is enough
// to tell a module-level helper from one inside an unrelated nested function.
"use strict";
const fs = require("fs");
const [file, offStr, ...names] = process.argv.slice(2);
const src = fs.readFileSync(file, "utf8");
const target = Number(offStr);
const stack = []; // {ch, at}
let stackAtTarget = null;
const decls = Object.create(null); for (const n of names) decls[n] = [];
const idStart = /[A-Za-z_$]/, idChar = /[A-Za-z0-9_$]/;
let lastSig = ""; // last significant token kind for regex detection
const kwBeforeRegex = new Set(["return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw", "instanceof", "yield", "await"]);
let i = 0; const n = src.length;
function blockPath() { return stack.filter(s => s.ch === "{").map(s => s.at); }
while (i < n) {
  if (stackAtTarget === null && i >= target) stackAtTarget = blockPath();
  const c = src[i];
  if (c === "/" && src[i + 1] === "/") { while (i < n && src[i] !== "\n") i++; continue; }
  if (c === "/" && src[i + 1] === "*") { i = src.indexOf("*/", i + 2) + 2; continue; }
  if (c === '"' || c === "'") { const q = c; i++; while (i < n && src[i] !== q) { if (src[i] === "\\") i++; i++; } i++; lastSig = "v"; continue; }
  if (c === "`") { // template: handle ${ } by pushing a marker
    i++;
    while (i < n && src[i] !== "`") {
      if (src[i] === "\\") { i += 2; continue; }
      if (src[i] === "$" && src[i + 1] === "{") { stack.push({ ch: "${", at: i }); i += 2; break; }
      i++;
    }
    if (src[i] === "`") { i++; lastSig = "v"; }
    continue;
  }
  if (c === "/") {
    const regexOk = lastSig === "" || lastSig === "op" || lastSig === "(" || lastSig === "kw";
    if (regexOk) { // regex literal
      i++; let cls = false;
      while (i < n) { const d = src[i]; if (d === "\\") { i += 2; continue; } if (d === "[") cls = true; else if (d === "]") cls = false; else if (d === "/" && !cls) break; else if (d === "\n") break; i++; }
      i++; while (i < n && idChar.test(src[i])) i++; lastSig = "v"; continue;
    }
    i++; lastSig = "op"; continue;
  }
  if (c === "{" || c === "(" || c === "[") { stack.push({ ch: c, at: i }); i++; lastSig = c === "(" || c === "[" ? "(" : "op"; continue; }
  if (c === "}" ) {
    const top = stack.pop();
    if (top && top.ch === "${") { // back into template
      i++;
      while (i < n && src[i] !== "`") { if (src[i] === "\\") { i += 2; continue; } if (src[i] === "$" && src[i + 1] === "{") { stack.push({ ch: "${", at: i }); i += 2; break; } i++; }
      if (src[i] === "`") { i++; lastSig = "v"; }
      continue;
    }
    i++; lastSig = "v"; continue;
  }
  if (c === ")" || c === "]") { stack.pop(); i++; lastSig = "v"; continue; }
  if (idStart.test(c)) {
    let j = i; while (j < n && idChar.test(src[j])) j++;
    const w = src.slice(i, j);
    if (names.includes(w)) {
      const before = src.slice(Math.max(0, i - 9), i);
      let k = j; while (src[k] === " ") k++;
      const after = src[k];
      let kind = null;
      if (/function\s*\*?\s*$/.test(before) && after === "(") kind = "function";
      else if (/(?:var|let|const)\s+$/.test(before)) kind = "var";
      else if (/[,]$/.test(before) && after === "=" && src[k + 1] !== "=" && src[k + 1] !== ">") kind = "list";
      const prev = src[i - 1], open = stack[stack.length - 1];
      if (!kind && open && open.ch === "(" && (prev === "(" || prev === ",") && (after === "," || after === ")" || after === "=")) kind = "param?";
      if (!kind && prev !== "." ) kind = "use";
      if (kind) decls[w].push({ at: i, kind, block: blockPath().slice(-1)[0] ?? -1, path: blockPath() });
    }
    i = j; lastSig = kwBeforeRegex.has(w) ? "kw" : "v"; continue;
  }
  if (/\s/.test(c)) { i++; continue; }
  if (/[0-9]/.test(c) || (c === "." && /[0-9]/.test(src[i + 1] || ""))) { i++; while (i < n && /[0-9A-Za-z_.]/.test(src[i])) i++; lastSig = "v"; continue; }
  i++; lastSig = "op";
}
const here = stackAtTarget || [];
console.log(`end of file: ${stack.length} unclosed bracket(s) (0 = lexer stayed in sync)`);
console.log(`offset ${target}: ${here.length} open blocks, innermost at ${here.slice(-3).join(",")}`);
if (process.env.L1_LIST) for (const nm of names) for (const d of decls[nm]) if (d.kind !== "use") {
  // shared prefix with the target's open-block path: how many of the target's enclosing blocks also enclose d
  let s = 0; while (s < d.path.length && s < here.length && d.path[s] === here[s]) s++;
  console.log(`  ${nm} ${d.kind}@${d.at} depth ${d.path.length} shares ${s} block(s) with target ${s === d.path.length ? "(ENCLOSES target)" : ""} ${JSON.stringify(src.slice(Math.max(0, d.at - 40), d.at + 50))}`);
}
for (const nm of names) for (const k of Object.keys(decls)) decls[k] = decls[k].filter(d => d.kind !== "use" && d.kind !== "param?");
for (const nm of names) {
  const vis = decls[nm].filter(d => d.block === -1 || here.includes(d.block));
  // a `function` declaration is visible in its block; var/list in the enclosing function block (approximated by block)
  vis.sort((a, b) => b.path.length - a.path.length);
  console.log(`${nm}: ${decls[nm].length} declaration(s); visible here: ` +
    (vis.length ? vis.map(d => `${d.kind}@${d.at} (depth ${d.path.length}) ${JSON.stringify(src.slice(d.at, d.at + 70))}`).join(" | ") : "none"));
}
