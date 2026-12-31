r"""ENG1: stage every accepted engine patch into ENG1\src (worktree of ace3e3b + patch 190).

    python stage.py            # copy, update manifest hashes, verify; prints one line per check

Inputs are the hand-over files, each checked by sha256 first. The port263 edit files are checked the
way build.py's sources step checks them (scripts/buildlib/sources.py apply_patches): apply_edits(raw,
edits) must give exactly the manifest's output sha256. Because FB2/FB3 change the edit files, the
manifest's output sha256 for those 4 classes must change too, or the sources step stops with
"patch for ... did not produce the expected source". The raw files come from SRC\build\raw (SRC3's
sources run), checked against the manifest's raw sha256.
"""
import hashlib, json, os, shutil, subprocess, sys

H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
E = os.path.join(H, 'ENG1-engine-patch-stage')
ST = os.path.join(E, 'src')
SRC = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src'
sys.path.insert(0, os.path.join(ST, 'scripts'))
import source_edits  # the stage's own copy (unchanged from ace3e3b)


def sha(b): return hashlib.sha256(b).hexdigest().upper()
def rd(p): return open(p, 'rb').read()


EDITS = [  # (hand-over file, its sha256, stage edit path, expected java from the hand-over, owner)
    (r'FB2-server-fallback-ports\patches\port263\net\minecraft\world\entity\LivingEntity.json',
     '22BF320CB6C69A98FAC46F9F84C1A64E1216C1912CDBED13EF12A60C7BDC5949',
     'port263/net/minecraft/world/entity/LivingEntity.json', r'FB2-server-fallback-ports\patches\java\LivingEntity.java', 'FB2'),
    (r'FB2-server-fallback-ports\patches\port263\net\minecraft\server\level\ServerLevel.json',
     '442301EE40AD57A0434939A5068CAE75BD07135AB082907FF5167FC4B6225644',
     'port263/net/minecraft/server/level/ServerLevel.json', r'FB2-server-fallback-ports\patches\java\ServerLevel.java', 'FB2'),
    (r'FB2-server-fallback-ports\patches\port263\net\minecraft\server\level\ChunkMap.json',
     'D92E5FEEDF4FA5C07AFB7959BA8C59D6F5DD71BE75D8F5A1AA085EFFC088BE3E',
     'port263/net/minecraft/server/level/ChunkMap.json', r'FB2-server-fallback-ports\patches\java\ChunkMap.java', 'FB2'),
    (r'FB3-render-fallback-ports\engine\EntityRenderDispatcher.port263.json',
     'BA0AA14CA7F2DDBBCC39EAAD7E1AE10754C8B1374A5AF913426171001C0F145C',
     'port263/net/minecraft/client/renderer/entity/EntityRenderDispatcher.json', r'FB3-render-fallback-ports\engine\EntityRenderDispatcher.java', 'FB3'),
]
WEBMIXIN = (r'FB5-chop-frame-locals\patches\scripts\mod_engine\mixin\WebMixin.java',
            '3925BE98B664F24A23773D72999DCAA1B6B476542F667990CD5341E235021422',
            'scripts/mod_engine/mixin/WebMixin.java', '2611D77E594B51E8C2F259F0E33DE4C95AF5C06097818A136EC2B183D653FBD7')
S34 = (r'S34-modjar-inflate\S34-modjar-inflate.patch', 'ED44AF4C8DE054C41A2D10AF47BB1A521B104D3ADE24139373C9E222CF342A7B',
       'target_teavm_263/src/main/java/net/minecraft/client/web/mods/ModJarInspector.java',
       '7DA5182FE43A2B5761BEE0DC8D4EC0807EB9E5FC9066F61EB6FF39CFD6097FFD', r'S34-modjar-inflate\src\new\ModJarInspector.java')


def main():
    man_p = os.path.join(ST, 'patches', 'manifest.json')
    man_txt = rd(man_p).decode('utf-8')
    man = json.loads(man_txt)
    by_edit = {}
    for fam, ent in man['classes'].items():
        for o in ent['outputs']:
            by_edit.setdefault(o['edits'], []).append((fam, ent, o))
    for hp, hh, ep, jv, owner in EDITS:
        src_b = rd(os.path.join(H, hp))
        assert sha(src_b) == hh, ('hand-over file changed', hp)
        uses = by_edit[ep]
        assert len(uses) == 1, (ep, len(uses))
        fam, ent, o = uses[0]
        raw_p = os.path.join(SRC, 'build', 'raw', fam.replace('/', os.sep) + '.java')
        raw_b = rd(raw_p)
        assert sha(raw_b) == ent['raw'].upper(), ('raw differs from manifest', fam)
        raw = raw_b.decode('utf-8')
        cur_edits = rd(os.path.join(ST, 'patches', ep))
        old_out = source_edits.apply_edits(raw, json.loads(cur_edits)).encode('utf-8')
        assert sha(old_out) == o['sha256'].upper(), ('current edit does not give manifest sha', ep)
        new_out = source_edits.apply_edits(raw, json.loads(src_b)).encode('utf-8')
        want = rd(os.path.join(H, jv))
        assert new_out == want, ('new edit does not give the hand-over java', ep)
        old_h, new_h = o['sha256'], sha(new_out).lower()
        assert man_txt.count(old_h) == 1, ('manifest hash not unique', old_h)
        man_txt = man_txt.replace(old_h, new_h)
        shutil.copyfile(os.path.join(H, hp), os.path.join(ST, 'patches', ep))
        print('%s %-70s raw ok | old edit -> manifest %s ok | new edit -> %s == %s | manifest %s -> %s'
              % (owner, ep, old_h[:12], sha(new_out)[:12], os.path.basename(jv), old_h[:12], new_h[:12]))
    open(man_p, 'wb').write(man_txt.encode('utf-8'))
    json.loads(rd(man_p))  # still valid JSON

    hp, hh, sp, base = WEBMIXIN
    b = rd(os.path.join(H, hp)); assert sha(b) == hh
    assert sha(rd(os.path.join(ST, sp))) == base, 'WebMixin base differs'
    open(os.path.join(ST, sp), 'wb').write(b)
    print('FB5 %s base %s.. -> %s..' % (sp, base[:12], hh[:12]))

    hp, hh, sp, base, newf = S34
    assert sha(rd(os.path.join(H, hp))) == hh
    assert sha(rd(os.path.join(ST, sp))) == base, 'ModJarInspector base differs'
    r = subprocess.run(['git', '-C', ST, 'apply', '-v', os.path.join(H, hp)], capture_output=True, text=True)
    print('S34 git apply rc %d %s' % (r.returncode, (r.stderr or r.stdout).strip().replace('\n', ' | ')))
    assert r.returncode == 0
    assert rd(os.path.join(ST, sp)) == rd(os.path.join(H, newf)), 'S34 result differs from D\\src\\new'
    print('S34 %s == S34\\src\\new\\ModJarInspector.java (%s..)' % (sp, sha(rd(os.path.join(ST, sp)))[:12]))

    # end-to-end: every manifest output whose edit file changed reproduces its (new) manifest sha
    man = json.loads(rd(man_p))
    n = 0
    for fam, ent in man['classes'].items():
        for o in ent['outputs']:
            if o['edits'] in {e[2] for e in EDITS}:
                raw = rd(os.path.join(SRC, 'build', 'raw', fam.replace('/', os.sep) + '.java')).decode('utf-8')
                out = source_edits.apply_edits(raw, json.loads(rd(os.path.join(ST, 'patches', o['edits'])))).encode('utf-8')
                assert sha(out).lower() == o['sha256'], fam
                n += 1
    print('manifest end-to-end: %d changed outputs reproduce their manifest sha256' % n)


if __name__ == '__main__':
    main()
