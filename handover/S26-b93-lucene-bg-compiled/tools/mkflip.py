"""S26 result mutation: translator-570 whose new compiled path returns murmurhash3_x86_32 ^ 1 (must be caught by cmp.py)."""
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
t = open(os.path.join(S, 'scratch', 'translator-570.js'), encoding='utf-8').read()
a = 'function __s3Run(l,n,y,I,desc,md){l.__s3in=1+(0|l.__s3in);try{return l._callFound(n,y,I,desc)}'
assert t.count(a) == 1
t = t.replace(a, 'function __s3Run(l,n,y,I,desc,md){l.__s3in=1+(0|l.__s3in);try{var __r=l._callFound(n,y,I,desc);return md&&"murmurhash3_x86_32"===md.name?__r^1:__r}', 1)
open(os.path.join(S, 'scratch', 'translator-570-mut-flip.js'), 'w', encoding='utf-8').write(t); print('flip written')
