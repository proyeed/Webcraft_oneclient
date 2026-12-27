import os
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-14-WHAT-TO-TEST.txt'
prev = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-13-WHAT-TO-TEST.txt'
head = r'''Webcraft v31 preview b93-14 (Webcraft 26.3.3-beta.93, all 140 mods) - what to test
Files: webcraft-v31-preview-b93-14.html and webcraft-v31-preview-b93-14-lithium.html (same code, different cache name)
b93-14 = b93-13 + S11's recipe 290:
  - the start-up countdown box now keeps ticking even while the page is frozen (its digits are animated by the
    browser's compositor, which runs while the page's own thread is busy);
  - a [S11] Console line for every freeze over 200 ms during start-up, and one "[S11] stall summary" at the lobby.
Nothing turns a mod, mixin or port off. Static checks only: not opened in a browser yet.

FIRST CHECK: THE COUNTDOWN (Lithium copy; F12 > Console, gear > "Preserve log")
1. Watch the countdown box ("about M:SS left") during the whole start, especially at "Compiling mods" and the two
   resource passes. Does it keep ticking every second the whole time, or does it stop and jump?
2. Is there only ONE box with ONE time in it (not two times on top of each other)?

SECOND CHECK: THE STALL SUMMARY
- In the lobby, Console filter  S11 stall summary  : copy that one line. (Filter  [S11] stall  shows each freeze;
  copy the 5 longest if there are many.)

THIRD CHECK: PICTURE AND SPEED (same as b93-13's first check)
1. Console filter  B93-12  : copy the first 3 "[B93-12] view: ..." lines, then resize the window a little (or F11
   twice) and copy 1 more.
2. Console filter  LAG1  : copy the [LAG1] lines (lobby, a menu, a server if you can).
3. Say whether the player/blocks still look squished and whether it still feels like 1 FPS.

THEN: b93-13's checks (NET1 PolyPlus lines, icons, Right Shift, F5), below, unchanged.
===== v31-preview-b93-13-WHAT-TO-TEST.txt =====
'''
open(OUT, 'w', encoding='utf-8').write(head + open(prev, encoding='utf-8', errors='replace').read())
print(OUT, os.path.getsize(OUT))
