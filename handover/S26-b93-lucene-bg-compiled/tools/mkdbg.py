"""S26: debug copy of translator-570 that logs __s26Nat answers and every __s3Fn refusal (harness use only)."""
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
t = open(os.path.join(S, 'scratch', 'translator-570.js'), encoding='utf-8').read()
a = 'function __s26Nat(l,C,name,desc,f){'
assert t.count(a) == 1
t = t.replace(a, 'function __s26Nat(l,C,name,desc,f){var __r=__s26NatX(l,C,name,desc,f);globalThis.__s26dbg&&console.log("[S26dbg] nat",C&&C.name,name,desc,!!f,f&&f.fn&&!!f.fn.__isCompiled,__r&&__r.map(function(g){return (g.owner&&g.owner.name)+":"+!!(g.fn&&g.fn.__isCompiled)+":"+!!(g.fn&&g.fn.__waits)}).join(","));return __r}function __s26NatX(l,C,name,desc,f){', 1)
a = 'function __s3Fn(l,f,desc,d,stk){'
assert t.count(a) == 1
t = t.replace(a, a + 'var __q=__s3FnX(l,f,desc,d,stk);globalThis.__s26dbg&&!__q&&console.log("[S26dbg] fn false",f&&f.owner&&f.owner.name,f&&f.fn&&f.fn.__methodDef&&f.fn.__methodDef.name,desc,d);return __q}function __s3FnX(l,f,desc,d,stk){', 1)
a = 'function __s3Chk(l,c,m,d,stk){'
assert t.count(a) == 1
t = t.replace(a, a + 'var __q=__s3ChkX(l,c,m,d,stk);globalThis.__s26dbg&&!__q&&console.log("[S26dbg] chk false",c&&c.name,m&&m.name,m&&m.descriptor,d);return __q}function __s3ChkX(l,c,m,d,stk){', 1)
open(os.path.join(S, 'scratch', 'translator-570-dbg.js'), 'w', encoding='utf-8').write(t); print('dbg written')
