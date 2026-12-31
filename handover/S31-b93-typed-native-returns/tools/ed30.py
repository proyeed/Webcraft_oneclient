"""S30: make tools\\s30.js.txt (600b JS) from S29's s29.js.txt: a small, allocation-free __s29Ok front for the cached
answers (cached negative/positive entry hit, dead method, non-Lucene class); the unchanged proof moves to __s29Ok1."""
import os
T = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(T, 's29.js.txt'), encoding='utf-8').read()
a = 'function __s29Ok(l,T,y,I,S){l.__s29k=null;var md=T.__methodDef,c=T.__clsObj;if(!md||!c)return!1;var h=md.__s29c,v;if(h&&h.dead&&1023&++h.n)return!1;v=__s3V(l);'
assert t.count(a) == 1
b = 'function __s29Ok1(l,T,y,I,S){var md=T.__methodDef,c=T.__clsObj;if(!md||!c)return!1;var h=md.__s29c,v;v=__s3V(l);'
front = ('function __s29Gq(l,G,y,I,S){for(var i=0;i<G.length;i++){var g=G[i],o=S?I[g.ri]:0===g.ri?y:I[g.ri-1],j;'
         'for(j=0;j<g.ch.length;j++){if("#"===__s29Sig(l,o).charAt(0))return!1;o=l.getField(o,g.ch[j][0],g.ch[j][1],g.ch[j][2])}'
         'if(__s29Sig(l,o)!==g.g)return!1}return!0}\n'
         'function __s29Ok(l,T,y,I,S){l.__s29k=null;var md=T.__methodDef,h,E,j,c;if(!md)return!1;h=md.__s29c;'
         'if(void 0===h){c=T.__clsObj;if(c&&!1===c.__s29r)return!1}'
         'else{if(h.dead&&1023&++h.n)return!1;if(h.v===__s3V(l)){if(h.dead)return!1;E=h.E;'
         'try{for(j=0;j<E.length;j++)if(__s29Gq(l,E[j].G,y,I,S))return!!E[j].ok&&(l.__s29k=md,!0)}catch(x){return!1}'
         'if(E.length>=8)return!1}}return __s29Ok1(l,T,y,I,S)}\n')
t = t.replace(a, front + b, 1)
open(os.path.join(T, 's30.js.txt'), 'w', encoding='utf-8').write(t)
print('ok', len(t))
