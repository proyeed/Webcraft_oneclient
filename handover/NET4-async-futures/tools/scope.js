// NET4: lexical brace chain at given anchors in a minified translator (strings, templates, comments, regex skipped).
// Prints, for each anchor, the offsets of the open braces enclosing it and the text before each brace.
// usage: ELECTRON_RUN_AS_NODE=1 KiroCrew.exe scope.js <translator.js> <anchor1> <anchor2> ...
'use strict';
const fs = require('fs');
const s = fs.readFileSync(process.argv[2], 'utf8');
const anchors = process.argv.slice(3).map(a => { const i = s.indexOf(a); if (i < 0) throw new Error('no anchor ' + a); return [a, i]; });
const want = anchors.map(x => x[1]).sort((a, b) => a - b);
const out = new Map();
const stack = []; // {kind:'{'|'${', at}
const tmpl = []; // stack depth at which a template ${ was opened
let i = 0, n = s.length, w = 0, lastSig = '';
const regexOk = () => { const c = lastSig; if (c === '') return true; if (/[(,=:\[!&|?{};+\-*%<>~^]/.test(c)) return true; return /(?:^|[^\w$])(return|typeof|case|do|else|in|of|new|delete|void|throw|instanceof|yield|await)$/.test(s.slice(Math.max(0, i - 12), i)); };
function readTemplate() { // at char after ` or after } closing ${
  while (i < n) { const c = s[i]; if (c === '\\') { i += 2; continue; } if (c === '`') { i++; lastSig = 'x'; return; } if (c === '$' && s[i + 1] === '{') { stack.push({ k: '${', at: i }); tmpl.push(stack.length); i += 2; lastSig = '{'; return; } i++; }
}
while (i < n) {
  while (w < want.length && want[w] <= i) { out.set(want[w], stack.filter(x => x.k === '{').map(x => x.at)); w++; }
  const c = s[i];
  if (c === '/' && s[i + 1] === '/') { const j = s.indexOf('\n', i); i = j < 0 ? n : j; continue; }
  if (c === '/' && s[i + 1] === '*') { const j = s.indexOf('*/', i + 2); i = j < 0 ? n : j + 2; continue; }
  if (c === '"' || c === "'") { i++; while (i < n && s[i] !== c) { if (s[i] === '\\') i++; i++; } i++; lastSig = 'x'; continue; }
  if (c === '`') { i++; readTemplate(); continue; }
  if (c === '/' && regexOk()) { i++; let cls = false; while (i < n) { const d = s[i]; if (d === '\\') { i += 2; continue; } if (d === '[') cls = true; else if (d === ']') cls = false; else if (d === '/' && !cls) break; else if (d === '\n') break; i++; } i++; while (/[a-z]/.test(s[i])) i++; lastSig = 'x'; continue; }
  if (c === '{') { stack.push({ k: '{', at: i }); lastSig = '{'; i++; continue; }
  if (c === '}') { const top = stack.pop(); if (top && top.k === '${') { tmpl.pop(); i++; readTemplate(); continue; } lastSig = '}'; i++; continue; }
  if (!/\s/.test(c)) lastSig = c;
  i++;
}
console.log('end depth', stack.length);
for (const [a, at] of anchors) {
  const ch = out.get(at) || [];
  console.log(`== ${a.slice(0, 50)} @${at} depth ${ch.length}`);
  ch.slice(-6).forEach(b => console.log('   {@' + b + '  ' + JSON.stringify(s.slice(Math.max(0, b - 70), b + 1))));
}
const ch = anchors.map(([, at]) => out.get(at) || []);
for (let k = 1; k < ch.length; k++) { const p = ch[0], q = ch[k]; const prefix = p.every((v, j) => q[j] === v); console.log(`anchor ${k} sees anchor 0's scope: ${prefix} (common ${p.filter((v, j) => q[j] === v).length}/${p.length})`); }
