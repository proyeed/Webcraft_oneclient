"""S28: one table row per harness run in logs\\offline-<tag>.txt. usage: summ.py [tag]"""
import json, sys, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
tag = sys.argv[1] if len(sys.argv) > 1 else '590'
for l in open(os.path.join(S, 'logs', 'offline-' + tag + '.txt'), encoding='utf-8', errors='replace'):
    if ' :: {' not in l: continue
    out, j = l.split(' :: ', 1)
    d = json.loads(j)
    print('%-38s %-28s %-4s m%d docs %4d ops %11s ms %6d yields %4d viol %d s28log %d gntCompiled %6d bytes %d' % (
        out.strip(), d['tr'], d['mode'], d['probeMode'], d['docs'], format(d['opsReturned'], ','), d['ms'], d['yieldSleeps'],
        d['s3Violations'], d['s28log'], d.get('gntCompiled', -1), d['outBytes']))
