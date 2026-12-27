import os
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-15-WHAT-TO-TEST.txt'
prev = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-14-WHAT-TO-TEST.txt'
head = r'''Webcraft v31 preview b93-15 (Webcraft 26.3.3-beta.93, all 140 mods) - what to test
Files: webcraft-v31-preview-b93-15.html and webcraft-v31-preview-b93-15-lithium.html (same code, different cache name)
b93-15 = b93-14 + three changes:
  - S13 recipe 295: an [S13] Console line for every time the page waits more than 1 s on background work, naming
    what it waits in and which background threads ran meanwhile.
  - S14 recipe 300: [S14] compile cache lines (hit or miss, why, and how many seconds the cache saved).
  - S14 "F1": the compile cache is no longer thrown away when you open a new preview. Its name now depends only
    on the parts that change compiled mod code, so a later preview that only changes the loading screen or log
    lines can start "warm" instead of compiling everything again. This first b93-15 start is still cold.
Nothing turns a mod, mixin or port off. Static checks only: not opened in a browser yet.

FIRST CHECK: copy these Console lines from ONE COLD START and then ONE F5 (Lithium copy; F12 > Console, gear >
"Preserve log"; keep the window size the same until step 3)
1. Filter  B93-12  : the first 3 "[B93-12] view: ..." lines (picture size and frames that reach the canvas).
2. Filter  LAG1  : the [LAG1] lines from the lobby.
3. Resize the window a little (or F11 twice) and copy 1 more "[B93-12] view:" line. Say whether the player and
   blocks still look squished and whether it still feels like 1 FPS.
4. Filter  S13  : every "[S13] ..." line (main-thread waits).
5. Filter  S14  : every "[S14] compile cache ..." line, from the page and from the worker. On the cold start
   expect "miss"; after F5 expect "hit" with about 1000+ classes reused.
6. Filter  B93-15  : the "[B93-15] new build opened: kept the Mixin cache ..." line (cold start only).
7. Press F5 once and repeat steps 1, 2, 4 and 5 for the F5 start.

THEN: b93-14's checklist (countdown, [S11] stall summary) and the older ones, below, unchanged.
===== v31-preview-b93-14-WHAT-TO-TEST.txt =====
'''
open(OUT, 'w', encoding='utf-8').write(head + open(prev, encoding='utf-8', errors='replace').read())
print(OUT, os.path.getsize(OUT))
