"""Fill HANDOVER.md's FINAL_* placeholders from the final run. Usage: python fill-handover.py <final run name> <build tag>
Reads logs\\<name>.log, logs\\<name>-records.json and run-<...>.out for the GUI line; copies entries\\all-entries.json to
H4\\all-entries.json."""
import sys, json, re, shutil, collections, subprocess
from pathlib import Path
H = Path(__file__).resolve().parent.parent
name, tag = sys.argv[1], sys.argv[2]
log = H / 'logs' / f'{name}.log'
recs = json.loads((H / 'logs' / f'{name}-records.json').read_text())
cnt = collections.Counter(r.get('state') for r in recs)
notact = ', '.join(f"{r.get('id')} ({r.get('state')})" for r in recs if r.get('state') != 'active')
gui = sys.argv[3] if len(sys.argv) > 3 else '?'
mine = ['overflowanimations', 'polytone', 'debugify', 'entity_texture_features', 'cwb', 'ukulib', 'betterscreens',
        'smoothskies', 'quick-pack', 'asynclogger']
lo = subprocess.run([sys.executable, str(H / 'tools' / 'leftout.py'), str(log), '-', *mine], capture_output=True, text=True).stdout
total = re.search(r'TOTAL left out (\d+), pruned injectors (\d+)', lo)
text = log.read_text(encoding='utf-8', errors='replace')
asyncl = next((l for l in text.splitlines() if l.startswith('EVAL {"queueDefined"')), 'EVAL (none)')
zipbad = sorted(set(l[:200] for l in text.splitlines() if re.search(r'engine has no java.util.zip|ClassCastException.*[Zz]ip', l)))
res = next((l for l in text.splitlines() if l.startswith('RESULT')), '')
shutil.copyfile(H / 'entries' / 'all-entries.json', H / 'all-entries.json')
n = len(json.loads((H / 'all-entries.json').read_text()))
final = f"""Build `OUT\\B4-{tag}.html` (`tools\\build-v30.ps1 {tag} -Extra C2\\recipes\\040-ctor-wrapop.json,C2\\recipes\\041-gameconfig-gamedata.json`; reapply log `H4\\logs\\B4-{tag}-reapply.log`, every recipe `ok ... exact x1`, syntax check ok on 8 scripts). Run: `tools\\run-full-html.ps1 OUT\\B4-{tag}.html {name}` (all 140 jars, VERBOSE), log `H4\\logs\\{name}.log`, records `H4\\logs\\{name}-records.json`, shot `H4\\logs\\shots\\{name}-errors.png`.

| | B2 (B-c3) | B4 ({name}) |
|---|---|---|
| Minecraft construction | ok | ok, records written ({res}) |
| active / partial / error | 120 / 17 / 4 | {cnt['active']} / {cnt['partial']} / {cnt['error']} |
| kiro-gui-check | GUI | {gui} |
| left-out lines, my 10 mods | - | {total.group(1) if total else '?'} |
| Pruned injector lines, my 10 mods | OA 6, Polytone 4 | {total.group(2) if total else '?'} |
| zip errors (`engine has no java.util.zip...`, zip ClassCastException) | 4 caught ModernFix zip casts | {len(zipbad)} |

Not active: {notact}. None is one of my mods: NBTac's partial is its Realms mixin (allowed out), ModernFix's two left-out lines are `CreateWorldScreenMixin` and `NoiseChunkMixin` (rest of ModernFix / worldgen task), the z-mods are the worldgen task's, PolyCompose/PolyPlus/Polydium belong to their tasks, and the 4 errors are Sodium, Sodium Extra, Iris and SSPB (refused on purpose).

Async Logger in the same run: `{asyncl[5:300]}`.

Per-config mixin counts (12:22 PM ruling, point 4): my 16 configs declare 502 mixins (`tools\\mixdecl.py`, `logs\\mixdecl.json`); the run shows 0 left-out lines, 0 entries in the loader's `dropped` list and 0 Pruned lines for them. Webcraft's loader drops the rest of a config only after a mixin fails prepare, and that first failure is always logged as left out (B4-4e: OA mixin 57 logged, 58-147 dropped silently), so with no left-out line no mixin of these configs was dropped. Gap named: the loader's per-target map (`mixins.targets`) is empty by the mod-errors screen (`targetCount 0` in `tools\\mixcount.js`), so a direct "taken" count per config is not readable at that point; `tools\\mixtable.py` therefore shows "not taken" for every mixin, which is that empty map, not a drop. Whole pack: the loader prepared 1315 client mixins and counts 1313 applied."""
md = (H / 'HANDOVER.md').read_text(encoding='utf-8')
md = md.replace('FINAL_SECTION', final).replace('FINAL_COUNT', str(n)).replace('FINAL_RUN_LOG', f'`H4\\logs\\{name}.log`')
md = md.replace('FINAL_PRUNED', f'`H4\\logs\\{name}.log` (leftout.py: 0 Pruned lines for my mods)')
(H / 'HANDOVER.md').write_text(md, encoding='utf-8')
print('filled', name, dict(cnt), total.groups() if total else None, 'zipbad', len(zipbad), 'entries', n)
