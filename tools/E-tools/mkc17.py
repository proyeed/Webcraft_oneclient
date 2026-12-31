r"""E7: build E-c17 = the Polydium task's c6a set (handover\C6-polydium-scoped\ready-scoped-relocations.txt, 03:05)
with the OneClient task's 071 replaced by my 070, and my PolyCompose GlDeviceAccessor/RenderTargetFbo port entries
(ET\ports-extra\E7-*.json) first among the ports. Other tasks' files are only read (copied into ET\stage-c17).
Usage: python mkc17.py [tag]   (default c17) -> OUT\E-<tag>.html"""
import glob, json, os, shutil, subprocess, sys

W = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work'
OUT = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
WC, A2, E = W + '\\webcraft-C', W + '\\webcraft-A2', W + '\\webcraft-E'
HO = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
ET = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
tag = sys.argv[1] if len(sys.argv) > 1 else 'c17'
RECIPES = [WC + r'\recipes\010-v29-hooks-C.json', HO + r'\D-beta70\recipes\020-updater-off.json',
           HO + r'\C2-polydium-rest\recipes\040-ctor-wrapop.json', HO + r'\C2-polydium-rest\recipes\041-gameconfig-gamedata.json',
           HO + r'\C2-polydium-rest\recipes\042-gameconfig-game-field.json',
           A2 + r'\pinned\030-accessor-ifaces.E4-1838.json',
           A2 + r'\recipes\040-A2-queue-iterator-remove.json', A2 + r'\recipes\050-A2-narrator-speech.json',
           A2 + r'\recipes\060-A2-native-nbt-alloc-mixins.json',
           os.environ.get('E8_070') or E + r'\recipes\070-plugin-mixins-config.json',  # mine, in place of A2's 071 (E8_070: a diagnosis-only variant)
           WC + r'\recipes-extra\b3-zip-only.json', HO + r'\C3-polydium-leftovers\recipes\047-c3-zip-engine.json',
           A2 + r'\recipes\080-A2-collections-sequenced.json', A2 + r'\recipes\092-A3-connectscreen-native-hooks.json']
RECIPES += [p for p in os.environ.get('E_EXTRA_RECIPES', '').split(';') if p]  # E9: e.g. my 095 on top
for r in RECIPES:
    if not os.path.exists(r): sys.exit('missing recipe ' + r)
S = ET + '\\stage-' + tag
if os.path.isdir(S): shutil.rmtree(S)
groups = [('p1-e7', glob.glob(ET + r'\ports-extra\E7-*.json')), ('p2-a2', None),
          ('p3-c6c', [HO + r'\C6-polydium-scoped\ports\C6-C-entries.json']),
          ('p4-b5', [HO + r'\B5-b4-rows\entries\b5-entries.json']),
          ('p5-c5', [HO + r'\C5-polydium-140\ports\C5-renderthreadstack.json']),
          ('p6-c6', [HO + r'\C6-polydium-scoped\ports\C6-polydium-relocated.json', HO + r'\C6-polydium-scoped\ports\C6-D-entries-scoped.json'])]
dirs = []
for name, files in groups:
    d = S + '\\' + name; dirs.append(d)
    if files is None: shutil.copytree(A2 + '\\ports', d); continue
    os.makedirs(d)
    for f in files: shutil.copy(f, d + '\\' + os.path.basename(f))
v29 = json.load(open(HO + r'\D-beta70\ports\000-v29-ports.json', encoding='utf-8'))
keep = [e for e in v29 if not (e['name'].startswith('Polydium: ') and ' left out (' in e['name'])]
print('v29', len(v29), 'kept', len(keep), 'Polydium switch-offs dropped', len(v29) - len(keep))
d = S + '\\p7-v29'; os.makedirs(d); dirs.append(d)
json.dump(keep, open(d + '\\000-v29-ports-noPolydiumOff.json', 'w'), separators=(',', ':'))
cmd = ['python', E + r'\tools\reapply.py', OUT + r'\D-webcraft-26.3.3-beta.70.html', OUT + '\\E-%s.html' % tag]
for r in RECIPES: cmd += ['--recipes', r]
for d in dirs: cmd += ['--ports', d]
cmd += ['--gpu', HO + r'\D-beta70\gpu-relocations.json', '--tag', tag]
env = dict(os.environ); env['PATH'] = r'C:\Users\JJ\AppData\Local\Kiro-Cli' + ';' + env['PATH']
sys.exit(subprocess.call(cmd, env=env))


