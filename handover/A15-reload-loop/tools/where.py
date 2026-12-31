p = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\p4\x-out\jvm\js_translator.js'
b = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\p4\x-out\js_all\js_boot_main.js'
for path, pats in ((p, ['function Rs(e)', '6e4<=Date.now()-i._ts', 'l=Rs();if(3<=l)', 'return Rs(0),{action:"reload",isolated:!0', 'engineTitle:function', 'action:"vanilla"', 'engineRecoverFromFailure:function']),
                   (b, ['mods failed to prepare; continuing', 'modded game failed; recovering', 'modded startup failed; recovering', 'location.reload()'])):
    s = open(path, encoding='utf-8').read()
    for pat in pats:
        i = -1
        while True:
            i = s.find(pat, i + 1)
            if i < 0:
                break
            line = s.count('\n', 0, i) + 1
            col = i - (s.rfind('\n', 0, i) + 1)
            print(path.split('x-out\\')[1], repr(pat), 'line', line, 'col', col)
