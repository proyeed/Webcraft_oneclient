import os
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-9-WHAT-TO-TEST.txt'
prev8 = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-8-WHAT-TO-TEST.txt'
prev7 = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-7-WHAT-TO-TEST.txt'
head = r'''Webcraft v31 preview b93-9 (Webcraft 26.3.3-beta.93, all 140 mods) - what to test
Files: webcraft-v31-preview-b93-9.html and webcraft-v31-preview-b93-9-lithium.html (same code, different cache name)
b93-9 = b93-7 + S10's start-up countdown (recipe 215, the same as in b93-8) + recipe 250 (B93-9):
  - What we think happened in your b93-7-lithium run: when you alt-tab during the long load, Chrome can take the
    page's graphics (its WebGL context) away. Webcraft then shows only the plain red loading colour (the Mojang logo
    lives in graphics memory, so it's gone too), and when you come back it reloads the page to rebuild the graphics.
    That's the "pass 1 again". Webcraft has done this since before beta.90.
  - New risk in beta.93: if the start fails while the graphics are lost, beta.93 blames a mod for it and switches that
    mod off for good (state.txt). b93-9 stops that: a failure while the graphics are lost, while the tab is in the
    background, or within 10 s of coming back, blames no mod. The page reloads with every mod still on.
  - New Console lines: "[B93-9] tab hidden / visible again", "[B93-9] WebGL context lost / restored", and
    "[B93-9] Mixin asked for class bytes of <class> and none exist here" (to find the class behind the
    "AnalyzerException ... ClassInfo.isInterface() on null" error you sent; that error also appears in our good b90-5
    runs, so it is not what reloaded or froze your game).
Nothing turns a mod, mixin or port off. Static checks only: not opened in a browser yet.

FIRST CHECK: ALT-TAB DURING PASS 1 AND PASS 2 (start with the Lithium copy, as last time)
1. F12 > Console, gear > tick "Preserve log". Open webcraft-v31-preview-b93-9-lithium.html.
2. While the bar says pass 1 (or "Loading resources, pass 1"), alt-tab to another window for about 30 seconds,
   then come back.
3. Do it again during pass 2 (the bar starts over at 0 for pass 2).
4. Each time, write down what you see when you come back: the bar keeps going / red screen without the logo /
   the page starts over / it freezes.
5. In the Console filter type  B93-9  and copy every line. Also filter  WebGL2  and copy the
   "[26.3-web] WebGL2 context lost ..." and "... reloading to rebuild GPU resources" lines if they are there.
6. If it starts over: the line "[B93-9] Starting game with mods failed while ...; no mod is blamed" means b93-9's
   fix kicked in. Copy it, and the 20 lines before it.
7. If it freezes (no bar movement for 2 minutes, tab visible): copy the LAST 40 Console lines, and say whether
   the countdown or the bar text still changes.
8. After it reaches the menu: filter  B93-7  and copy the "[B93-7] state.txt turns off ..." and
   "[B93-7] lobby check: ..." lines. "state.txt off: none" means no mod was switched off by the alt-tab.
9. Then do the same once WITHOUT alt-tabbing, so we can compare.

SECOND CHECK: the AnalyzerException
- Filter  AnalyzerException  : if it is there, copy the [B93-9] "Mixin asked for class bytes of ..." lines that come
  just BEFORE it (they name the class Mixin could not read).

THEN: b93-8's checklist (S10 countdown), then b93-7's checklist, below, unchanged.
'''
parts = [head]
for p in (prev8, prev7):
    if os.path.exists(p):
        parts.append('===== ' + os.path.basename(p) + ' =====\n' + open(p, encoding='utf-8', errors='replace').read())
open(OUT, 'w', encoding='utf-8').write('\n'.join(parts))
print(OUT, os.path.getsize(OUT), [os.path.exists(p) for p in (prev8, prev7)])
