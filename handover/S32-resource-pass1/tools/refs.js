// S32: scope-exact list of every reference to the variables declared by `let tn=new Map,an=new Map`
// (the hooked-method wrapper's before/after listener maps) in a translator dump.
// usage (ELECTRON_RUN_AS_NODE=1): KiroCrew.exe refs.js TRANSLATOR.js [NAMES=tn,an] [ANCHOR]
const fs = require('fs');
const NM = 'C:/Users/JJ/.kiro/crew/workspace/wt-d-tools/node_modules/';
const acorn = require(NM + 'acorn'); const escope = require(NM + 'eslint-scope');
const file = process.argv[2]; const names = (process.argv[3] || 'tn,an').split(',');
const anchor = process.argv[4] || 'let tn=new Map,an=new Map;';
const src = fs.readFileSync(file, 'utf8');
const at = src.indexOf(anchor); if (at < 0 || src.indexOf(anchor, at + 1) >= 0) throw new Error('anchor count != 1');
const ast = acorn.parse(src, { ecmaVersion: 'latest', sourceType: 'script', ranges: true, allowHashBang: true, allowReturnOutsideFunction: true });
const sm = escope.analyze(ast, { ecmaVersion: 2022, sourceType: 'script' });
// parent links
const parent = new Map();
(function walk(n, p) { if (!n || typeof n.type !== 'string') return; parent.set(n, p);
  for (const k in n) { if (k === 'range' || k === 'start' || k === 'end') continue; const v = n[k];
    if (Array.isArray(v)) v.forEach(c => c && typeof c.type === 'string' && walk(c, n)); else if (v && typeof v.type === 'string') walk(v, n); } })(ast, null);
const out = [];
for (const sc of sm.scopes) for (const v of sc.variables) {
  if (!names.includes(v.name)) continue;
  const d = v.defs[0]; if (!d || d.node.range[0] < at - (+process.argv[6] || 5) || d.node.range[0] > at + (+process.argv[5] || anchor.length)) continue;
  out.push('== ' + v.name + ' declared at ' + d.node.range[0] + ' refs ' + v.references.length);
  const kinds = {};
  for (const r of v.references) {
    const id = r.identifier, p = parent.get(id); let kind;
    if (r.isWrite()) kind = 'WRITE';
    else if (p.type === 'MemberExpression' && p.object === id) {
      const prop = p.computed ? '[computed]' : p.property.name; const pp = parent.get(p);
      kind = (pp.type === 'CallExpression' && pp.callee === p ? 'call .' : 'read .') + prop;
    } else kind = 'ESCAPE ' + p.type;
    kinds[kind] = (kinds[kind] || 0) + 1;
    out.push('  ' + kind.padEnd(16) + ' @' + id.range[0] + '  ' + src.slice(Math.max(0, id.range[0] - 60), id.range[0] + 60).replace(/\n/g, ' '));
  }
  out.push('  kinds ' + JSON.stringify(kinds));
}
console.log(out.join('\n'));
