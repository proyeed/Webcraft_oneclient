import os
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-10-WHAT-TO-TEST.txt'
prev = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-9-WHAT-TO-TEST.txt'
head = r'''Webcraft v31 preview b93-10 (Webcraft 26.3.3-beta.93, all 140 mods) - what to test
Files: webcraft-v31-preview-b93-10.html and webcraft-v31-preview-b93-10-lithium.html (same code, different cache name)
b93-10 = b93-9 (countdown + alt-tab fix) + recipe 260 (B93-10).

WHY YOUR LOBBY FROZE (your b93-7-lithium Console log)
- The OneClient lobby did start ("Lobby reveal: Wave"). From frame 22 every frame failed with
  "Cannot invoke org/joml/Matrix4f.set(...) on null", Suspected Mods: PolyPlus, PolyTime.
- The null is PolyPlus's pause/lobby renderer matrix "polyplus$bobPose". Webcraft's port keeps it in a small helper
  class, webcraft/compat/statics/MixinPauseRenderer. That helper is inside the Webcraft AWT stand-ins jar
  (webcraft-awt-standins.jar), and your mod list does not have that jar: your Console says
  "Soft-stubbing unknown class: webcraft/compat/statics/MixinPauseRenderer" just before the first failed frame.
- All our test runs that reached the lobby had that jar installed as a 141st mod. Our earlier runs without it
  froze with exactly your error.
- b93-10 now carries the stand-ins jar inside the page, so you don't need to install anything. If you already
  have it installed, b93-10 uses yours. If you switched it off in the mod list, it stays off.
Nothing turns a mod, mixin or port off. Static checks only: not opened in a browser yet.

FIRST CHECK: THE ONECLIENT LOBBY DRAWS
1. F12 > Console, gear > tick "Preserve log". Open webcraft-v31-preview-b93-10-lithium.html (you used Lithium).
2. In the Console filter type  B93-10  : you should see
     [B93-10] Webcraft AWT stand-ins (webcraft-awt-standins.jar, ...) come with this build: ...
3. Wait for the menu. Expected: the OneClient lobby scene, moving (not frozen), with the top bar
   Play / Wardrobe / Marketplace / Social / ...
4. Filter  frame attempt  : expected none. Filter  Matrix4f  : expected none.
   Filter  Lobby swap was left open  : expected none.
5. Filter  Soft-stubbing unknown class: webcraft/  : expected none (that was the cause).
6. Press Right Shift: OneConfig should open. Escape, then F5 once: the lobby should come back.
7. If it still freezes: copy the first "frame attempt ... failed" block (about 400 lines from "[ERROR] 26.3-web -
   frame attempt" down to the line after "Caused by"), the 20 lines before it, and every "Soft-stubbing unknown
   class" line.
8. Also send the [B93-7] lobby check line and the [B93-9] lines, as in b93-9's checklist.

THEN: b93-9's checklist (alt-tab during pass 1 and pass 2, and the rest), below, unchanged.
===== v31-preview-b93-9-WHAT-TO-TEST.txt =====
'''
open(OUT, 'w', encoding='utf-8').write(head + open(prev, encoding='utf-8', errors='replace').read())
print(OUT, os.path.getsize(OUT))
