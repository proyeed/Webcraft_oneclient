"""E9 copy (ET\mk-a6e.py, read-only use of A2/C/D files): A6's a6j1 set (a4-build-c6.py defaults: 071, 093, 094) with A2's 071 replaced by my 070, plus my 095 and my PolyCompose GlDeviceAccessor/RenderTargetFbo port entries first -> OUT\E-TAG.html. Original doc: builds OUT\\A2-TAG.html on the Polydium task's c6a set (ready-scoped-relocations.txt, 03:05)
plus A4's own recipes (E 032, E 070, A4 093). Takes the shared lock for the repack, like a2-build.py."""
import sys, subprocess
from pathlib import Path
r = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2')
W = r.parent
OUT = W.parent / 'outputs'
HO = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
WC = W / 'webcraft-C'
E = W / 'webcraft-E' / 'recipes'
tag = sys.argv[1]
diag = '--diag' in sys.argv
M1 = '--m1' in sys.argv
rec = [WC / 'recipes' / '010-v29-hooks-C.json', HO / 'D-beta70' / 'recipes' / '020-updater-off.json',
       HO / 'C2-polydium-rest' / 'recipes' / '040-ctor-wrapop.json', HO / 'C2-polydium-rest' / 'recipes' / '041-gameconfig-gamedata.json',
       HO / 'C2-polydium-rest' / 'recipes' / '042-gameconfig-game-field.json',
       E / '030-accessor-ifaces.json',  # E9: my live 030 (dust accessor retry) in place of A2's pinned E4 copy E / '032-engine-mixin-field-inits.json',
       r / 'recipes' / '040-A2-queue-iterator-remove.json', r / 'recipes' / '050-A2-narrator-speech.json',
       r / 'recipes' / '060-A2-native-nbt-alloc-mixins.json', *([r / 'recipes' / '071-A2-plugin-accessors-hold-keptmesh.json'] if M1 else [E / '070-plugin-mixins-config.json', E / '095-split-callers-of-changed.json', E / '096-guirenderer-port-range-through-mixins.json']),  # E9: --m1 = a6j1 exactly (071) but my 030; else my 070 + 095
       WC / 'recipes-extra' / 'b3-zip-only.json', HO / 'C3-polydium-leftovers' / 'recipes' / '047-c3-zip-engine.json',
       r / 'recipes' / '080-A2-collections-sequenced.json', r / 'recipes' / '092-A3-connectscreen-native-hooks.json', r / 'recipes' / '094-A6-renderiteminhand-native-hooks.json',
       (r / 'recipes-test' / '093s-A5-early-class-mixin-field-inits-statics.json') if '--093s' in sys.argv else (r / 'recipes' / '093-A4-early-class-mixin-field-inits.json')]
if diag:
    rec += [r / 'recipes-diag' / '099-A2-diag-npe-stack.json', r / 'recipes-diag' / '098-A4-diag-exception-trace.json',
            r / 'recipes-diag' / '097-A4-diag-log-causes.json']
ports = ([] if M1 else [Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\ports-e7')]) + [r / 'ports', r / 'ports-c6' / 'p2', r / 'ports-c6' / 'p3', r / 'ports-c6' / 'p4', r / 'ports-c6' / 'p5', r / 'ports-c6' / 'p5b', r / 'ports-d-nopolydium']  # copies of the Polydium task's files (C6 ready, order kept)
cmd = [sys.executable, str(r / 'tools' / 'reapply.py'), str(OUT / 'D-webcraft-26.3.3-beta.70.html'), str(OUT / f'E-{tag}.html')]
for x in rec: cmd += ['--recipes', str(x)]
for x in ports: cmd += ['--ports', str(x)]
cmd += ['--gpu', str(HO / 'D-beta70' / 'gpu-relocations.json'), '--tag', 'E' + tag]
print(' '.join(cmd), flush=True)
rc = subprocess.run(cmd).returncode
sys.exit(rc)

