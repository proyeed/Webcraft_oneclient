"""S28: print short context around literal hits in the dumped translator/bridge. usage: grep.py <dir> <ctxbefore> <ctxafter> <max> key..."""
import sys, os
d, b, a, mx = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
for f in ['jvm_js_translator.js', 'jvm_js_bridge.js']:
    t = open(os.path.join(d, f), encoding='utf-8').read()
    for k in sys.argv[5:]:
        p = t.find(k); n = t.count(k)
        print('==', f, repr(k), n)
        c = 0
        while p >= 0 and c < mx:
            print('   @%d' % p, t[max(0, p - b):p + a].replace('\n', ' '))
            p = t.find(k, p + 1); c += 1
