"""S30: h600.js S30_FAST report also prints V8 protector cells (needs --allow-natives-syntax), before and after the run."""
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h600.js')
t = open(p, encoding='utf-8').read()
a = "function __fr(tag) { if (!__F) return;"
assert t.count(a) == 1
P = ['ArraySpeciesProtector', 'IsConcatSpreadableProtector', 'MapIteratorProtector', 'SetIteratorProtector', 'ArrayIteratorProtector',
     'StringIteratorProtector', 'NoElementsProtector', 'TypedArraySpeciesProtector', 'RegExpSpeciesProtector', 'PromiseSpeciesProtector']
code = "const __pr = {}; for (const n of %s) { try { __pr[n] = new Function('return %%' + n + '()')(); } catch (e) { __pr[n] = 'n/a'; } } console.log('S30PROT', tag, JSON.stringify(__pr));" % repr(P).replace("'", '"')
t = t.replace(a, a + ' ' + code, 1)
open(p, 'w', encoding='utf-8').write(t)
print('ok')
