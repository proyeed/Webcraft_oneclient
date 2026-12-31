"""Show the shape of the mixcount EVAL line in a run log (read-only). Usage: python evalpeek.py <log>"""
import sys, json
for line in open(sys.argv[1], encoding='utf-8', errors='replace'):
    if line.startswith('EVAL {"errors"'):
        d = json.loads(line[5:])
        for k, v in d.items():
            if isinstance(v, list):
                print(k, 'list', len(v), json.dumps(v[:2])[:400])
            elif isinstance(v, dict):
                print(k, 'dict', len(v), json.dumps(dict(list(v.items())[:3]))[:400])
            else:
                print(k, type(v).__name__, str(v)[:200])
