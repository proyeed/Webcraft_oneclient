r"""ENG1: write the 4 port263 sources the staged edit files produce (what build.py sources will write), into work\gen.
Same apply_edits + raw as the sources step; the stage's manifest sha256 is asserted for each."""
import hashlib, json, os, sys
E = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage'
ST = os.path.join(E, 'src'); SRC = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src'
sys.path.insert(0, os.path.join(ST, 'scripts'))
import source_edits
CH = {'port263/net/minecraft/world/entity/LivingEntity.json', 'port263/net/minecraft/server/level/ServerLevel.json',
      'port263/net/minecraft/server/level/ChunkMap.json', 'port263/net/minecraft/client/renderer/entity/EntityRenderDispatcher.json'}
man = json.load(open(os.path.join(ST, 'patches', 'manifest.json'), encoding='utf-8'))
for fam, ent in man['classes'].items():
    for o in ent['outputs']:
        if o['edits'] not in CH: continue
        raw = open(os.path.join(SRC, 'build', 'raw', fam.replace('/', os.sep) + '.java'), 'rb').read().decode('utf-8')
        out = source_edits.apply_edits(raw, json.load(open(os.path.join(ST, 'patches', o['edits']), encoding='utf-8'))).encode('utf-8')
        assert hashlib.sha256(out).hexdigest() == o['sha256'], fam
        p = os.path.join(E, 'work', 'gen', o['path'].replace('port263/java/', '').replace('/', os.sep))
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(out)
        print(p)
