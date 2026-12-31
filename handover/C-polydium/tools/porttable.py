"""Markdown table of C's port entries (from names.json, edit specs and the built C-entries.json)."""
import json, glob, os
C = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-C'
names = json.load(open(C + r'\tools\names.json', encoding='utf-8'))
rows = []
for k, v in names.items(): rows.append((k, 'Java rewrite `WC\\src\\' + k.replace('/', '\\').replace('.class', '.java') + '`', v))
for s in sorted(glob.glob(C + r'\edits\*.spec')):
    h = {l.split(None, 1)[0][1:]: l.split(None, 1)[1].strip() for l in open(s, encoding='utf-8') if l.startswith('#class ') or l.startswith('#name ')}
    rows.append((h['class'], 'bytecode edit `WC\\edits\\' + os.path.basename(s) + '`', h['name']))
built = {e['name']: e['length'] for e in json.load(open(C + r'\ports\C-entries.json', encoding='utf-8'))}
print('| # | class (polydium-1.4.25+26.2.jar) | how | entry name (26.2 target -> 26.3 target) | replaces |')
print('|---|---|---|---|---|')
for i, (k, how, name) in enumerate(sorted(rows), 1):
    cls = k.split('/')[-1][:-6]
    rep = 'v28 `Polydium: ' + ('vulkan/' if '/vulkan/' in k else '') + cls + ' left out (browser GUI renderer)`' if '/mixin/client/perf/' in k else '- (helper class, never switched off)'
    if cls == 'MixinAudioDeviceReuseLibrary': rep = 'v27 `Polydium: MixinAudioDeviceReuseLibrary left out (no OpenAL devices to keep open in the browser)`'
    if cls == 'MixinInitialScreensProfile': rep += '; Codex `Polydium: original profile cache optimization using relocated authlib type`'
    if cls in ('MixinBufferBuilderElements', 'MixinBlocksParallelCache'): rep += '; v29 filter clause'
    flag = '' if name in built else ' (not in last build)'
    print('| %d | `%s` | %s | %s%s | %s |' % (i, k, how, name.replace('|', '/'), flag, rep))
