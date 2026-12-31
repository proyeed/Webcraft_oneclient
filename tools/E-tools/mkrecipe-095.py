r"""Build recipe 095 (E9, owner E): a method whose own body calls a method that mixins changed in the same class runs whole.
usage: mkrecipe-095.py <out.json>

Webcraft splits a changed method when Mixin only put code in front of it or before its returns: JavaScript runs what the
mixins put in, then the engine's own copy of the method (web$own$<name>). That engine copy calls the class's other
methods inside the engine. When one of those callees was itself changed by a mixin and the engine has no hook slot for it
(26.3 GuiRenderer.executeDraw: no slot, its engine copy is reached only from engine code), the engine copy calls the
unchanged callee and the mixin never runs. Case: PolyCompose's Mixin_GuiRendererKeptMeshes executeDraw HEAD (drawKept,
cancellable) on 26.3, while Chatting/others put code in front of executeDrawRange so executeDrawRange is split and
web$own$executeDrawRange draws every GuiRenderer$Draw with Minecraft's executeDraw. Kept meshes emit no vertices of their
own once captured, so the OneClient card was blank.
Here, before splitting, each candidate's original body is scanned for invoke* of a method of the same class that this
transform changed (any edit key other than its own) and that the engine cannot reach through a hook (about(callee).never: no engine copy reachable by a slot, the bytecode-only case); such a method is run whole from its transformed bytecode instead, so
its calls go through the class's method table and reach the merged callee. Methods whose callees no mixin changed are split
as before, and Minecraft's own code runs unchanged where no mixin targets it.
"""
import json, sys, subprocess
ET = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
anchor = 'c.push(j))}}}for(let t of f){var y=p.findIndex('
ins = ('{let __ed=new Set;for(let e=0;e<t.length;e+=3)__ed.add(t[e]);for(let q=p.length-1;q>=0;q--){let T=p[q],B=T.old&&T.old.code?T.old.code.bytes:null,at=B?Sl(B):null,hit=null;'
       'if(!at)continue;for(let z=0;z<at.length-1&&null===hit;z++){let op=B[at[z]];if(op>=182&&op<=185){let R=a.cp[jl(B,at[z]+1)];'
       'R&&R.owner===a.name&&"<init>"!==R.name&&R.name+R.descriptor!==T.from&&R.name+R.descriptor!==T.k&&__ed.has(R.name+R.descriptor)&&!0===r(R.name+R.descriptor).never&&(hit=R.name+R.descriptor)}}'
       'if(null!==hit){p.splice(q,1);c.includes(T.k)||c.push(T.k);"undefined"!=typeof console&&console.info&&console.info("[E-095] "+a.name+"."+T.k+" runs whole: its body calls "+hit+", which a mixin changed and the engine has no hook for")}}}')
repl = 'c.push(j))}}}' + ins + 'for(let t of f){var y=p.findIndex('
open(ET + r'\chk095.js', 'w', encoding='utf-8').write('function z(a,t,p,c,Sl,jl,r){' + ins + '}')
if subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe', '--check', ET + r'\chk095.js']): sys.exit('syntax error')
json.dump([{"id": "E-split-callers-of-changed", "target": "jvm:js_translator.js", "anchor": anchor, "replacement": repl, "count": 1}],
          open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('ok', len(repl))
