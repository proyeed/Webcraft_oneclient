// CD2: old-vs-new table from two t_cd2 outputs. usage: table.js old.txt new.txt
const fs = require('fs'); const rd = f => { const m = {}; let n = null; for (const l of fs.readFileSync(f, 'utf8').split('\n')) {
  if (l.startsWith('## ')) { n = l.slice(3).trim(); m[n] = { name: n }; continue; } if (!n) continue; const o = m[n];
  let x; if ((x = /"Start-up took" box on screen ([\d.?]+)/.exec(l))) o.box = x[1];
  if ((x = /worst \|shown-true\| (\d+) s at (\d+) s \("([^"]*)", true ([\d:]+)\) once updated after compile \(bar (\d+) s\); before that (\d+) s/.exec(l))) Object.assign(o, { w: +x[1], at: x[2], sh: x[3], tr: x[4], bar: +x[5], w0: +x[6] });
  if ((x = /0:00 before lobby (\d+) s/.exec(l))) o.z = x[1]; if ((x = /median err (\d+)%/.exec(l))) o.med = x[1]; } return m; };
const O = rd(process.argv[2]), N = rd(process.argv[3]);
const fx = (o, f5) => o.w == null ? '0' : o.w + (f5 && o.w > o.bar ? ' **over**' : '') + ' (' + o.at + ' s, ' + o.sh + ' / true ' + o.tr + ')';
console.log('| run | old: worst after compile (at, shown/true) | new: worst after compile (at, shown/true) | bar | old/new before compile | old/new box s |');
console.log('|---|---|---|---|---|---|');
for (const k of Object.keys(N)) { if (!/ F5 /.test(k) && !/first start/.test(k)) continue; if (/Chromebook/.test(k) && !/F5/.test(k)) continue; const o = O[k] || {}, n = N[k];
  console.log(`| ${k.replace(/\(history: /, '(').replace(' on an empty device', '')} | ${o.w}${o.w > o.bar ? ' **over**' : ''} (${o.at} s, ${o.sh}/${o.tr}) | ${n.w}${n.w > n.bar ? ' **over**' : ''} (${n.at} s, ${n.sh}/${n.tr}) | ${n.bar} | ${o.w0}/${n.w0} | ${o.box}/${n.box} |`); }
