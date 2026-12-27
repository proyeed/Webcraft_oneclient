r"""For each Console log: every 'Reloading ResourceManager' line, with the nearest preceding hints of why
(pack screen open/close, a key press by the test driver, world join, Webcraft's mod pack extraction, title),
and whether it came before or after the first world join ('level=true player=true').
usage: reloads.py <log> [<log> ...]"""
import sys, re
HINT = re.compile(r'(PackSelectionScreen|PackedPacksScreen|screen=Pack\S*|^key \S+|^click|^CLICK|^KEY|extracted resource pack|'
                   r'boot: assets|level=true player=true|Connecting to|ConnectScreen|Language Reload|Set language|'
                   r'reloadResourcePacks|F3|Resource reload finished)')
for path in sys.argv[1:]:
    L = open(path, encoding='utf-8', errors='replace').read().splitlines()
    joined = None; n = 0
    print('==', path, len(L), 'lines')
    for i, l in enumerate(L):
        if joined is None and 'level=true player=true' in l: joined = i; print('   join at line', i)
        if 'Reloading ResourceManager:' in l:
            n += 1; hints = []
            for j in range(i - 1, max(-1, i - 4000), -1):
                s = L[j].replace('CONSOLE ', '')
                m = HINT.search(s if not s.startswith(('log ', 'info ', 'debug ', 'warning ', 'error ')) else s.split(' ', 1)[1])
                if m and 'ModPackResourcesUtil' not in s:
                    hints.append('%d:%s' % (j, s[:150]))
                if len(hints) >= 4: break
            print('   reload %d at line %d %s' % (n, i, 'AFTER join' if joined is not None else 'before join'))
            for h in hints: print('       <-', h)
