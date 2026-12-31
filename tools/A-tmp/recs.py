"""recs.py LOG ID... - print the MOD RECORDS entries for the given mod ids."""
import sys, json
b = open(sys.argv[1], 'rb').read()
t = b.decode('utf-16', 'replace') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8', 'replace')
for line in t.splitlines():
    if line.startswith('MOD RECORDS '):
        recs = json.loads(line[len('MOD RECORDS '):])
        for r in recs:
            if r['id'] in sys.argv[2:] or '--all' in sys.argv:
                print(json.dumps(r)[:500])
        print('total', len(recs))
