"""S29: one table row per harness run in logs\\offline-<tag>.txt plus the CMP lines. usage: summ600.py [tag]"""
import json, sys, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
tag = sys.argv[1] if len(sys.argv) > 1 else '600'
for l in open(os.path.join(S, 'logs', 'offline-' + tag + '.txt'), encoding='utf-8', errors='replace'):
    l = l.rstrip('\n')
    if l.startswith('CMP '):
        print(l[:220]); continue
    if ' :: {' not in l: continue
    out, j = l.split(' :: ', 1)
    d = json.loads(j)
    print('%-34s %-30s %-4s m%d docs %4d ops %11s ms %5d yields %4d viol %d s29log %d s29Compiled %6d bytes %d' % (
        out.strip(), d['tr'], d['mode'], d['probeMode'], d['docs'], format(d['opsReturned'], ','), d['ms'], d['yieldSleeps'],
        d['s3Violations'], d.get('s29log', 0), d.get('s29Compiled', 0), d['outBytes']))
