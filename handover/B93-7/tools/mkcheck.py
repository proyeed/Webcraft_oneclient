import os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-7'
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-7-WHAT-TO-TEST.txt'
head = r'''Webcraft v31 preview b93-7 (Webcraft 26.3.3-beta.93, all 140 mods) - what to test
Files: webcraft-v31-preview-b93-7.html and webcraft-v31-preview-b93-7-lithium.html
b93-7 = b93-6 + two changes, in BOTH copies (the two copies run the same code; only their cache name differs):
  - recipe 240 (B93-7): beta.93 is the first Webcraft that REMEMBERS a mod as switched off after a failed start.
    It writes "disabled=<jar>" into the game's saved mods/state.txt, and from then on every preview file on your
    PC starts without that jar, even after we fix the cause. b90 builds never did this. If PolyPlus, OneConfig,
    PolyCompose or Kotlin got switched off this way in one of your b93-3..b93-6 starts, no later build could show
    the OneClient lobby. b93-7 gives each jar Webcraft switched off itself one more start on each NEW build, and
    switches it back on in the mod list. On the first b93-7 start this covers every line already in state.txt.
    Jars you switch off yourself in the mod list from now on stay off.
  - recipe 214 (S9): one Console line when the resource pack list in options.txt changes (see the S9 check below).
  - Two new Console lines for the lobby: "[B93-7] state.txt turns off ..." and "[B93-7] lobby check: ...".
Nothing turns a mod, mixin or port off. Static checks only: not opened in a browser yet.

FIRST CHECK (EITHER COPY; you used the Lithium one last time, so start with webcraft-v31-preview-b93-7-lithium.html)
1. F12 > Console, gear > tick "Preserve log". Then open the file. Do NOT clear site data first.
2. Wait for the menu. Is it the OneClient lobby (PolyPlus scene, top bar Play / Wardrobe / Marketplace / Social ...)
   or a plain Minecraft title screen?
3. In the Console filter type  [B93-7]  and copy EVERY line it shows. The important ones:
     [B93-7] state.txt turns off N jar(s): ...      <- which jars Webcraft had switched off, and which it loaded again
     [B93-7] state.txt: switched ... back on        <- they now show as ON in the mod list again
     [B93-7] lobby check: screen=... | polyplus=... oneconfig=... | MainMenuReplacement replacesTitleScreen=...
             enabled=... lobbyFailed=... mainMenu=... | not active: ... | state.txt off: ...
     [B93-7] screen -> ...                          <- each screen change for the first 10 minutes
   (The lobby check line comes 4 s after the title and again after 60 s. Copy both.)
4. If it is NOT the OneClient lobby, also copy:
   a. Console filter  lobby  : especially a line "The lobby can't run, using the vanilla title screen until the next
      launch" and the 20 Console lines just BEFORE it (the error that made PolyPlus give up).
   b. Console filter  polyplus  : any line with "left out", "Skipping desktop menu takeover", "Pruned", "failed".
   c. Console filter  E-010  and  L3-230  : all lines.
   d. Console filter  Repeated startup  and  automatic reload  : any line (that means Webcraft started without mods).
   e. The mod list (Mods button / the list you pasted for b93-2): copy the rows for PolyPlus, OneConfig, PolyCompose,
      Fabric Language Kotlin, CrashPatch, Better Screens, and every row that is not "active"/plain (Incompatible,
      Checking requirements, Needs ..., Failed, or switched off). Say if PolyPlus or OneConfig has its switch OFF.
   How to read it (for us): polyplus=missing or a jar in "state.txt off" -> a jar is still switched off;
   lobbyFailed=true -> PolyPlus started but its lobby scene crashed (the line in 4a is the cause);
   replacesTitleScreen=false / mainMenu=VANILLA -> PolyPlus's own main-menu setting is "Vanilla" (OneConfig >
   PolyPlus > Main menu).
5. If it IS the OneClient lobby: press Right Shift (OneConfig should open), Escape, then F5 once and check the lobby
   comes back. Send the [B93-7] lines anyway.

S9 CHECK (resource pack screen extra reload)
1. In the lobby/title: Options > Resource Packs, change nothing, press Escape.
2. Copy the line starting with  [S9-214]  (if there is one) and count the "Reloading ResourceManager" lines after
   you pressed Escape.

THEN: b93-6's checklist (below), unchanged.
===== v31-preview-b93-6-WHAT-TO-TEST.txt =====
'''
prev = open(r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-6-WHAT-TO-TEST.txt', encoding='utf-8', errors='replace').read()
open(OUT, 'w', encoding='utf-8').write(head + prev)
print(OUT, os.path.getsize(OUT))
