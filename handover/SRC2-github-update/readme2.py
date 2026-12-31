import io
p = 'SRC1-b93-11-src/tree/README.md'
t = io.open(p, encoding='utf-8').read()
def rep(a, b):
    global t
    assert t.count(a) == 1, a[:60]
    t = t.replace(a, b)
rep('# Webcraft v31 preview b93-11: source', '# Webcraft v31 preview b93-15 / b93-16: source')
rep('This is the source of the two preview files JJ tested on 2026-12-27:\n\n- `webcraft-v31-preview-b93-11.html` (plain)\n- `webcraft-v31-preview-b93-11-lithium.html` (Lithium)',
    'This is the source of the newest preview files (2026-12-27):\n\n- `webcraft-v31-preview-b93-15.html` (plain) and `webcraft-v31-preview-b93-15-lithium.html` (Lithium)\n- `webcraft-v31-preview-b93-16.html` and `-lithium.html`: b93-15 plus one read-only size log recipe (`B93-16-squish/recipes`)\n\nThe first commit of this repo holds the b93-11 source; the history shows what each later build added.')
rep('Start with `handover/B93-11/HANDOVER.md` (what b93-11 adds)',
    'Start with `handover/B93-15/HANDOVER.md` and `handover/B93-16-squish/HANDOVER.md` (the newest builds), then `B93-14`, `B93-13`, `B93-12-lobby-avatar` and `B93-11` (what each build added)')
rep('| `B93-3/ports/*`, `B90-beta90/p1/ports/*`, `P90-4-b90-start/ports/P90-4`, `P1-pruned-injectors/ports` | all 644 ports |',
    '| `B93-3/ports/*`, `B90-beta90/p1/ports/*`, `P90-4-b90-start/ports/P90-4`, `P1-pruned-injectors/ports`, `NET1-polyplus-connection/ports` | all 645 ports |')
i = t.index('| `P1-preview/webcraft-awt-standins.jar`')
t = t[:i] + ('| `B93-12-lobby-avatar`, `NET1-polyplus-connection`, `B93-13`, `S11-startup-freezes`, `S13-long-calls`, `S14-compile-cache`, `B93-15`, `B93-16-squish` | the recipes added after b93-11 (see the apply order below), with tools, tests and each HANDOVER |\n'
             '| `LAG1-lobby-lag/recipes` | LAG1\'s two recipes as written; the build uses B93-13\'s renumbered copies (`B93-13/recipes/282-*`, `283-*`) |\n'
             '| `S13-long-calls/recipes-hold` | **held**: recipe 296 is NOT on any build line (see `recipes-hold/HELD.md`) |\n'
             '| `B93-12-lobby-avatar/xmldom` | source of the XML DOM stand-in jar; recipe 272 embeds the jar bytes, so the jar itself is not in the repo |\n') + t[i:]
i = t.index('## Recipe apply order'); j = t.index('## Build commands')
order_plain = ['B93-3/recipes','S7-b93-startup/recipes','S8-b93-one-reload/recipes','L2-early-ctor-plain/recipes','L3-b93-6/recipes','S9-b93-join-reload/recipes','B93-7/recipes','S10-countdown/recipes','B93-9-alttab/recipes','B93-10-lobby-render/recipes','P1-pruned-injectors/recipes','B93-12-lobby-avatar/recipes','NET1-polyplus-connection/recipes','B93-13/recipes','S11-startup-freezes/recipes','S13-long-calls/recipes','S14-compile-cache/recipes','B93-15/recipes']
order_l = ['B93-3/recipesL','S7-b93-startup/recipes','L1-lithium-blockinfo/recipes'] + order_plain[2:3] + order_plain[4:]
sec = ('## Recipe apply order\n\n`build93_11.py` passes recipes to `reapply.py` in this order: every `*.json` in the first folder (sorted by file name), then every `*.json` in each extra folder, in the order given on the command line. Paths are relative to `handover/`.\n\n'
       '**Plain (b93-15):**\n' + ''.join(f'{n}. `{d}`\n' for n, d in enumerate(order_plain, 1)) +
       f'\n**Lithium (b93-15-lithium):**\n' + ''.join(f'{n}. `{d}`\n' for n, d in enumerate(order_l, 1)) +
       f'\n**b93-16 / b93-16-lithium:** the b93-15 list plus `B93-16-squish/recipes` as step {len(order_plain)+1}.\n\n'
       '`S13-long-calls/recipes-hold` (recipe 296) is held and is on no line.\n\n'
       '**Port order** (first folder wins): `B93-3/ports/*` (sorted), `B90-beta90/p1/ports/*` (sorted), `P1-pruned-injectors/ports` and `NET1-polyplus-connection/ports` (from `B93_EXTRA_PORTS`, in that order), then `P90-4-b90-start/ports/P90-4`.\n\n')
t = t[:i] + sec + t[j:]
i = t.index('```powershell'); j = t.index('```', i + 5) + 3
P = ' '.join(d.replace('/', '\\') for d in order_plain[1:]).replace('P1-pruned-injectors\\recipes', '$P1\\recipes').replace('NET1-polyplus-connection\\recipes', '$NET1\\recipes')
L = ' '.join(d.replace('/', '\\') for d in order_l[1:]).replace('P1-pruned-injectors\\recipes', '$P1\\recipes').replace('NET1-polyplus-connection\\recipes', '$NET1\\recipes')
cmd = ('```powershell\n$P1 = "$PWD\\P1-pruned-injectors"\n$NET1 = "$PWD\\NET1-polyplus-connection"\n$env:B93_EXTRA_PORTS = "$P1\\ports;$NET1\\ports"\n'
       '$env:REAPPLY_TAG_MODE = "jvm"   # S14 F1: cache tag from ports + jvm:* recipes only (see B93-15 HANDOVER section 2)\n\n'
       f'# plain b93-15\n$env:B90_TAG = "B93-15"\npython B93-11\\tools\\build93_11.py B93-3\\recipes webcraft-v31-preview-b93-15.html {P}\n\n'
       f'# Lithium b93-15\n$env:B90_TAG = "B93-15L"\npython B93-11\\tools\\build93_11.py B93-3\\recipesL webcraft-v31-preview-b93-15-lithium.html {L}\n\n'
       f'# b93-16: the same two lines with B93-16-squish\\recipes added at the end, output webcraft-v31-preview-b93-16.html / -lithium.html, B90_TAG B93-16 / B93-16L\n```')
t = t[:i] + cmd + t[j:]
i = t.index('A good build ends with')
t = t[:i] + ('A good b93-15 build ends with `199 ok / 0 FAIL / 1 skip` (the skip is `S1-023`, expected), `645` ports and `syntax check: ok 10 scripts`, cache tag `wc-a1ab31dbe1` (plain) / `wc-b1eaca9ba0` (Lithium). '
             'The b93-15 builds had sha256 `3C946076…FFF171F6` (plain, 135,150,885 bytes) and `0487ADA0…A0D98D40` (Lithium, 135,150,889 bytes). b93-16 adds one recipe entry (`B93-16-size-line`); see its HANDOVER for its build results.\n')
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('ok')
