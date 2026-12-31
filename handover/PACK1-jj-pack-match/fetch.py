"""PACK1: build testpack-jj/mods from JJ's log jar list. Copies same-name jars from input_mods, downloads the rest
from Modrinth by exact file name, checks Modrinth's sha1 and sha512. Never writes to input_mods."""
import csv, json, hashlib, shutil, sys, time, urllib.request, urllib.parse
from pathlib import Path
HERE = Path(__file__).resolve().parent
INP = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
OUT = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\testpack-jj\mods')
OUT.mkdir(parents=True, exist_ok=True)
UA = {'User-Agent': 'kirocrew-webcraft-pack1/1.0 (offline test pack build)'}
API = 'https://api.modrinth.com/v2'

def get(url, data=None):
    for i in range(4):
        try:
            req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                         headers=dict(UA, **({'Content-Type': 'application/json'} if data else {})))
            with urllib.request.urlopen(req, timeout=60) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code == 429: time.sleep(10); continue
            raise
        except Exception:
            time.sleep(3)
    raise RuntimeError('failed ' + url)

def h(p, algo): return hashlib.new(algo, p.read_bytes()).hexdigest()

jj = sorted({r['jar'] for r in csv.DictReader(open(HERE / 'jj-log-jars.csv', encoding='utf-8'))})
inp = {p.name for p in INP.glob('*.jar')}
# old input_mods jar -> JJ jar (same mod, other version); project id comes from the old jar's sha1
PAIRS = {
 'appleskin-fabric-mc26.3-3.0.10.jar': 'appleskin-fabric-mc26.2-3.0.10.jar',
 'betterscreens-4.1.3+26.3-fabric.jar': 'betterscreens-4.0.4+26.2-fabric.jar',
 'cloth-config-fabric-26.3.172.jar': 'cloth-config-26.2.155.jar',
 'cwb-5.0.1+26.3.jar': 'cwb-5.0.0+26.2.jar',
 'fabric-api-0.170.0+26.3.jar': 'fabric-api-0.161.0+26.2.jar',
 'freelook-1.4.4.jar': 'freelook-2.3.5+mc26.2.jar',
 'Gamma-Utils-Fabric-3.2.3+mc26.4.jar': 'Gamma-Utils-Fabric-3.1.3+mc26.2.jar',
 'lithium-fabric-0.26.6+mc26.3.jar': 'lithium-fabric-0.25.3+mc26.2.jar',
 'modmenu-21.0.3.jar': 'modmenu-20.0.3.jar',
 'ukulib-fabric-2.2.1+26.3.jar': 'ukulib-fabric-2.1.1+26.2.jar',
 'ukus-armor-hud-fabric-0.14.1+mc26.3.jar': 'ukus-armor-hud-fabric-0.12.0+mc26.2.jar',
 'voicechat-fabric-2.6.28+26.3.jar': 'voicechat-fabric-2.6.27+26.2.jar',
 'WalksyLib-2.0.12+26.3.jar': 'WalksyLib-2.0.7+26.2.jar',
 'yet_another_config_lib_v3-3.9.12+26.3-fabric.jar': 'yet_another_config_lib_v3-3.9.7+26.2-fabric.jar',
}
GUESS = {  # search words for mods not in input_mods
 'AnchorOptimizer-1.3.1+26.3.jar': ['anchor optimizer'],
 'better-clouds-1.15.2+26.3-fabric.jar': ['better clouds'],
 'ConsumableOptimizer-2.2.4+26.3.jar': ['consumable optimizer'],
 'forcecloseloadingscreen-2.3.7.jar': ['force close loading screen'],
 'marlows-crystal-optimizer-2.0.0+mc26.1-26.3.jar': ['marlows crystal optimizer', 'crystal optimizer'],
 'morechathistory-2.0.0.jar': ['more chat history'],
 'moreculling-fabric-26.3-1.9.2.jar': ['more culling'],
 'placeholder-api-3.2.0+26.3.jar': ['placeholder api'],
 'shulkerboxtooltip-fabric-5.4.3+26.3.jar': ['shulker box tooltip'],
 'statuseffecttimer-2.0.0+26.3.jar': ['status effect timer'],
 'totemcounter-fabric-1.14.0+mc26.3.jar': ['totem counter'],
 'totemtweaks-1.3.0+mc26.3-fabric.jar': ['totem tweaks'],
}

# exact Modrinth slugs where the old jar's project or the search did not hold the file
# (freelook-1.4.4 is the 'freelook' project by Celibistrial, not input_mods' freelook-2.3.5 project)
SLUG = {'freelook-1.4.4.jar': ['freelook'], 'totemcounter-fabric-1.14.0+mc26.3.jar': ['totemcounter']}

def project_of(old):
    b = get(API + '/version_file/' + h(INP / old, 'sha1') + '?algorithm=sha1')
    return json.loads(b)['project_id'] if b else None

def find_in(pid, name):
    b = get(API + '/project/' + pid + '/version')
    if not b: return None
    for v in json.loads(b):
        for f in v['files']:
            if f['filename'] == name: return v, f
    return None

res = []
for j in jj:
    dst = OUT / j
    if j in inp:
        shutil.copy2(INP / j, dst)
        res.append(dict(jar=j, how='copied from input_mods', sha1=h(dst, 'sha1'), sha512='', project='', version='', url=''))
        continue
    hit, pids = None, list(SLUG.get(j, []))
    if j in PAIRS:
        pid = project_of(PAIRS[j]); pids += [pid] if pid else []
    for q in GUESS.get(j, []):
        b = get(API + '/search?limit=8&query=' + urllib.parse.quote(q) + '&facets=' + urllib.parse.quote('[["project_type:mod"]]'))
        pids += [x['project_id'] for x in json.loads(b)['hits']]
    for pid in pids:
        hit = find_in(pid, j)
        if hit: break
    if not hit:
        res.append(dict(jar=j, how='NOT FOUND on Modrinth', sha1='', sha512='', project=','.join(pids[:3]), version='', url=''))
        print('MISSING', j, flush=True); continue
    v, f = hit
    data = dst.read_bytes() if dst.exists() and h(dst, 'sha1') == f['hashes']['sha1'] else get(f['url'])
    s1, s5 = hashlib.sha1(data).hexdigest(), hashlib.sha512(data).hexdigest()
    ok = s1 == f['hashes']['sha1'] and s5 == f['hashes']['sha512']
    if not ok:
        res.append(dict(jar=j, how='HASH MISMATCH, not kept', sha1=s1, sha512=s5, project=v['project_id'], version=v['id'], url=f['url']))
        print('BADHASH', j, flush=True); continue
    dst.write_bytes(data)
    res.append(dict(jar=j, how='Modrinth download, sha1+sha512 match', sha1=s1, sha512=s5, project=v['project_id'],
                    version=v['id'] + ' ' + v['version_number'], url=f['url']))
    print('OK', j, v['version_number'], flush=True)

with open(HERE / 'testpack-jj-manifest.csv', 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
print('jars in testpack-jj/mods:', len(list(OUT.glob('*.jar'))))
