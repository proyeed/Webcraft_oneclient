"""S18: offline check of recipe 510b (ae memo) and 510a (replace fast path) against the original code, run in KiroCrew's Node.
usage: test510.py"""
import json, os, subprocess, tempfile
S18 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S18-b93-25-vfs-lookups'
R = {r['id']: r for r in json.load(open(os.path.join(S18, 'recipes', '510-S18-lookup-fast-paths.json'), encoding='utf-8'))}
b = R['S18-510b-modjar-parse-last']
js = ('var A=(function(){' + b['anchor'] + ';return ae})();var B=(function(){' + b['replacement'] + ';return ae})();\n'
      'var ins=["/_modjar/","/_modjar/x","/_modjar/x/","/_modjar/x/a/b//","/_modjar//a","/_modjar/x/assets/minecraft/a.png","/config/a","",null,undefined,"/_modjar/y/z"];\n'
      'var bad=0,n=0;for(var r=0;r<3;r++)for(var i=0;i<ins.length;i++)for(var j=0;j<2;j++){var a=A(ins[i]),c=B(ins[i]);n++;if(JSON.stringify(a)!==JSON.stringify(c)||typeof a!==typeof c){bad++;console.log("DIFF",ins[i],a,c)}if(c&&typeof c=="object")c.rel="MUT"}\n'
      'var rep=function(a,e,n){if(e===n)return a;if(0!==e.length)return a.indexOf(e)<0?a:a.split(e).join(n);{let t=n;for(let k=0;k<a.length;k++)t+=a[k]+n;return t}};'
      'var org=function(a,e,n){if(0!==e.length)return a.indexOf(e)<0?a:a.split(e).join(n);{let t=n;for(let k=0;k<a.length;k++)t+=a[k]+n;return t}};'
      'var cs=[["a/b/c","/","/"],["abc","",""],["abc","",""],["","",""],["a//b","/","/"],["x","x","x"],["abc","b","b"]];for(var q of cs){n++;if(rep(...q)!==org(...q)){bad++;console.log("DIFF replace",q)}}\n'
      'console.log("cases",n,"diffs",bad);process.exit(bad?1:0)')
p = os.path.join(tempfile.gettempdir(), 's18-test510.js'); open(p, 'w', encoding='utf-8').write(js)
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', p], env=env, capture_output=True, text=True)
print(r.stdout, r.stderr, 'exit', r.returncode); os.remove(p)
