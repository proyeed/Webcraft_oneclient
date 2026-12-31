"""S29 debug copy of a translator: records every method __s3Chk refuses (class, method, insn index, op, cp member)
in globalThis.__s3why. Diagnosis only; never shipped. usage: mkdbg.py <in.js> <out.js>"""
import sys
t = open(sys.argv[1], encoding='utf-8').read()
a = 'stk.delete(m);if(0===d||!ok){m.__s3v=v;m.__s3r=ok}return ok}'
assert t.count(a) == 1
rec = ('stk.delete(m);ok||!globalThis.__s3why||globalThis.__s3why.push([c&&c.name,m.name,m.descriptor,d,'
       '(function(){try{var I=Wt(m.code,c.cp).insns;for(var q=Math.min(i,I.length-1);q>=Math.max(0,i-1);q--){var o=I[q];if(o&&(o.op>=178&&o.op<=187||o.op===18||o.op===19)){var e=c.cp[o.idx];return o.op+"@"+o.pc+" "+(e?(e.owner||"")+"."+(e.name||"")+(e.descriptor||""):"?")}}return "i"+i}catch(x){return "x"}})()]);')
t = t.replace(a, rec + a[len('stk.delete(m);'):], 1)
open(sys.argv[2], 'w', encoding='utf-8').write(t)
print('dbg written', sys.argv[2])
