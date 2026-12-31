"""Search every script of a Webcraft HTML (inline scripts, boot slots, js_all members, p-jvm members) for a literal.
Usage: python htmlgrep.py <html> <literal> [context=300] [max=4]"""
import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\tools')
from wc import Html
html, lit = sys.argv[1], sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 300
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 4
h = Html(html)
srcs = {}
for i in range(len(h.inline)): srcs['inline:%d' % i] = h.inline_body(i)
for i, b in enumerate(h.boot_slots()): srcs['boot:%d' % i] = b
for k, v in h.js_all_members().items(): srcs['js_all:' + k] = v
if 'p-jvm' in h.spans:
    for k, v in h.jvm_members().items(): srcs['jvm:' + k] = v
L = lit.encode()
for k, v in srcs.items():
    n = v.count(L)
    if not n: continue
    print('####', k, 'count', n, 'size', len(v))
    i = v.find(L); c = 0
    while i >= 0 and c < mx:
        print(v[max(0, i - ctx):i + len(L) + ctx].decode('utf-8', 'replace')); print('----')
        i = v.find(L, i + 1); c += 1
