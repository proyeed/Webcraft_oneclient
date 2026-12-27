"""Make U1's own launcher-style folder (mcdir) from JJ's installs, read-only:
versions/26.3/26.3.jar (+json) and every library build.py's manifest needs, taken from
ModrinthApp or PrismLauncher when the sha1 matches the 26.3 version json, else downloaded from the
json's Mojang URL and sha1-checked (what a launcher does). assets: a junction to ModrinthApp's assets."""
import os, json, shutil, hashlib, urllib.request, subprocess
W = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(W, 'mcdir')
MR = r'C:\Users\JJ\AppData\Roaming\ModrinthApp\meta'
PR = r'C:\Users\JJ\AppData\Roaming\PrismLauncher'
SRC = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src'
vj = json.load(open(os.path.join(MR, 'versions', '26.3', '26.3.json')))
man = json.load(open(os.path.join(SRC, 'patches', 'manifest.json')))


def sha1(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()


os.makedirs(os.path.join(OUT, 'versions', '26.3'), exist_ok=True)
for n in ('26.3.jar', '26.3.json'):
    d = os.path.join(OUT, 'versions', '26.3', n)
    if not os.path.exists(d): shutil.copyfile(os.path.join(MR, 'versions', '26.3', n), d)
assert sha1(os.path.join(OUT, 'versions', '26.3', '26.3.jar')) == vj['downloads']['client']['sha1']
by_path = {}
for l in vj['libraries']:
    a = l.get('downloads', {}).get('artifact')
    if not a: continue
    p = a.get('path')
    if not p:
        g, art, ver, *cl = l['name'].split(':')
        p = '%s/%s/%s/%s-%s%s.jar' % (g.replace('.', '/'), art, ver, art, ver, ('-' + cl[0]) if cl else '')
    by_path[p] = a
for rel in man['libraries']:
    d = os.path.join(OUT, 'libraries', *rel.split('/'))
    a = by_path.get(rel)
    if os.path.exists(d) and (not a or sha1(d) == a['sha1']): continue
    os.makedirs(os.path.dirname(d), exist_ok=True)
    got = None
    for base in (os.path.join(MR, 'libraries'), os.path.join(PR, 'libraries')):
        s = os.path.join(base, *rel.split('/'))
        if os.path.exists(s) and (not a or sha1(s) == a['sha1']):
            shutil.copyfile(s, d); got = 'copy ' + base; break
    if not got:
        assert a, 'no download for ' + rel
        data = urllib.request.urlopen(a['url'], timeout=120).read()
        assert hashlib.sha1(data).hexdigest() == a['sha1'], rel
        open(d, 'wb').write(data); got = 'download ' + a['url']
    print(rel, got, flush=True)
if not os.path.exists(os.path.join(OUT, 'assets')):
    subprocess.check_call(['cmd', '/c', 'mklink', '/J', os.path.join(OUT, 'assets'), os.path.join(MR, 'assets')])
print('mcdir ok', OUT)
