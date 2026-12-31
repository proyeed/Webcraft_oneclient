"""S30: make tools\\s30A.js.txt from tools\\s30.js.txt: 600's per-method and per-class caches move off the hot
method-definition and class objects (md.__s29c, m.__s29d, c.__s29r) into WeakMaps held on the runtime
(l.__s29cm, l.__s29dm, l.__s29rm). Same keys, same values, same answers; only where they are stored changes."""
import os
T = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(T, 's30.js.txt'), encoding='utf-8').read()
R = [
 # __s29D decode cache
 ('if(m.__s29d&&m.__s29d.c===c)return m.__s29d;', 'var W=l.__s29dm||(l.__s29dm=new WeakMap),Y=W.get(m);if(Y&&Y.c===c)return Y;', 1),
 ('return m.__s29d={c:c,I:I,P:c.cp,G:G,S:S,np:np}}', 'Y={c:c,I:I,P:c.cp,G:G,S:S,np:np};W.set(m,Y);return Y}', 1),
 # front
 ('h=md.__s29c;if(void 0===h){c=T.__clsObj;if(c&&!1===c.__s29r)return!1}', 'h=(l.__s29cm||(l.__s29cm=new WeakMap)).get(md);if(void 0===h){c=T.__clsObj;if(c&&!1===(l.__s29rm||(l.__s29rm=new WeakMap)).get(c))return!1}', 1),
 # proof
 ('var h=md.__s29c,v;v=__s3V(l);', 'var CM=l.__s29cm||(l.__s29cm=new WeakMap),RM=l.__s29rm||(l.__s29rm=new WeakMap),h=CM.get(md),v,rr;v=__s3V(l);', 1),
 ('if(void 0===c.__s29r)c.__s29r="string"==typeof c.name&&0===c.name.indexOf("org/apache/lucene/");if(!c.__s29r||',
  'rr=RM.get(c);if(void 0===rr){rr="string"==typeof c.name&&0===c.name.indexOf("org/apache/lucene/");RM.set(c,rr)}if(!rr||', 1),
 ('h=md.__s29c={v:v,E:[],dead:!1,n:0}', 'h={v:v,E:[],dead:!1,n:0},CM.set(md,h)', 1),
]
for a, b, n in R:
    assert t.count(a) == n, (a, t.count(a))
    t = t.replace(a, b)
import re
assert not re.search(r'\.__s29[cdr](?![a-z])', t), re.search(r'\.__s29[cdr](?![a-z])', t)
open(os.path.join(T, 's30A.js.txt'), 'w', encoding='utf-8').write(t)
print('ok', len(t))
