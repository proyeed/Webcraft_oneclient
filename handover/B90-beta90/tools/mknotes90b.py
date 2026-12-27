"""mknotes90.py [RELOADFILE]: JJ's b90-1 notes, from the b88-3 checklist."""
import sys
src = open(r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b88-3-WHAT-TO-TEST.txt', encoding='utf-8').read()
body = src[src.index('1. Start-up'):src.index('NOT in this build')]
reload_txt = open(sys.argv[1], encoding='utf-8').read().rstrip() if len(sys.argv) > 1 else ''
head = r'''Webcraft v31 PREVIEW b90-2 on beta.90 - what is new and your test checklist
===========================================================================

File: webcraft-v31-preview-b90-2.html (in this folder). Built on Webcraft
beta.90, the newest Webcraft. Auto-update is turned off. Your b88 and b90-1 files are
not changed.

IMPORTANT: none of the changes below has run in a browser yet. You are the
first tester.


FIRST, before you open it the first time
----------------------------------------
1. Open the page you used before (any Webcraft file) in Chrome.
2. Press F12, click the "Console" tab, type this line and press Enter:
       localStorage.removeItem("minecraft.webmods.engineTries")
3. Close that tab. Now open webcraft-v31-preview-b90-2.html.
Why: Webcraft counts failed starts there. An old count from preview 3 can
make it give up and start without mods.
''' + (('\n' + reload_txt + '\n') if reload_txt else '') + r'''

What beta.90 itself changes for you
-----------------------------------
- Webcraft's own team added support for OneClient, OneConfig, PolyCompose,
  Overflow Animations and Freelook (their #154). OneConfig's settings code,
  copy/paste (clipboard) and PolyCompose's font drawing now have real support
  inside Webcraft itself.
- FancyMenu starts on 26.3 now (their #151).
- Old cached files are cleared better after an update (their #150).
- Where Webcraft's new support and Kiro's fixes do the same job, Kiro now uses
  Webcraft's. Where Webcraft's version switches part of a mod off, Kiro's real
  fix is kept (the OneClient card uses PolyCompose's real kept-mesh drawing).


What is new since preview 3
---------------------------
- The reload-loop fix (recipe 196): see "The reload loop" above.
- Start-failure counter is now per page (recipe 192), so one bad start in
  another tab no longer counts against this one.
- Better Screens fix (recipes 193 and 194): the welcome-card fix no longer
  rebuilds the GUI renderer's constructor, and late mixin parts are added back
  within half a second instead of 10 seconds.
- Still in: the blank-page fix from preview 3 (recipe 191), the card fix,
  the Polytone particle fix and the start-up speed fixes.


0. Before you start
-------------------
- Load your 140 mods from Desktop\OneClient_Decompile\input_mods, as before.
- Also add this ONE extra file as a mod (same file as before):
  C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-preview\webcraft-awt-standins.jar
  With beta.90 it still matters: its Java classes are fuller than Webcraft's
  new built-in ones, and Kiro set them to win when the file is loaded.
- Sodium, Sodium Extra, Iris and Sodium Shadowy Path Blocks show as "not
  supported". That is expected. No other mod should say "not supported".


What you should see
-------------------
After start-up (several minutes): the OneClient lobby with its 3D background
and the welcome card with text and buttons.


'''
tail = r'''Second file: webcraft-v31-preview-b90-2-lithium.html
----------------------------------------------------
The same build plus Lithium's pathfinding fix (about 15-25 seconds faster per
start). It has never run in a browser. Try it only AFTER b90-2 works; if it
goes black or breaks something b90-2 did not, go back to b90-2 and tell Kiro.


NOT in this build, and why
--------------------------
- The resource-pack folder fix (A11): it needs the big source build
  (about 30 minutes), which waits until you are not using the PC.
'''
out = head + body + tail
open(r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-2-WHAT-TO-TEST.txt', 'w', encoding='utf-8').write(out)
print(len(out))
