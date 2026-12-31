"""Write v31-preview-b90-4-WHAT-TO-TEST.txt: new b90-4 header + what Kiro ran, then the b90-3 checklist with file names moved to b90-4."""
SRC = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-3-WHAT-TO-TEST.txt'
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-4-WHAT-TO-TEST.txt'
import os
assert not os.path.exists(OUT)
old = open(SRC, encoding='utf-8').read()
body = old[old.index('FIRST, before you open it the first time'):]
for a, b in [('webcraft-v31-preview-b90-3-lithium.html', 'webcraft-v31-preview-b90-4-lithium.html'),
             ('webcraft-v31-preview-b90-3.html', 'webcraft-v31-preview-b90-4.html'),
             ('or b90-3 may give up', 'or b90-4 may give up'),
             ('Try it only AFTER b90-3 works; if it\ngoes black or breaks something b90-3 did not, go back to b90-3 and tell Kiro.',
              'Try it only AFTER b90-4 works; if it\ngoes black or breaks something b90-4 did not, go back to b90-4 and tell Kiro.'),
             ('The same build plus Lithium\'s pathfinding fix', 'The same build plus Lithium\'s pathfinding fix')]:
    body = body.replace(a, b)
head = """Webcraft v31 PREVIEW b90-4 on beta.90 - what is new and your test checklist
===========================================================================

File: webcraft-v31-preview-b90-4.html (in this folder). Built on Webcraft
beta.90. Auto-update is turned off. Your b88 and b90-1 to b90-3 files are
not changed.

THIS ONE HAS RUN. Kiro ran it overnight in its own test Chrome with all 140
mods plus the stand-ins file, starting from an empty browser profile, and
read the whole Console:
- It reached the OneClient lobby (about 5 minutes on the first start, with
  the lobby 3D background, about 4 minutes after F5). No mod was held
  back, no "failed to load - restarting" line, no automatic reload.
- Agree on the welcome card, then "Skip setup", then "Skip tour": the full
  OneClient lobby.
- Right Shift opened OneConfig (its Mods page), before and after F5.
- After F5 the Agree card did not come back. Only one short "Where to
  change this later" card shows; press "Got it".
b90-3 was the same except Right Shift did nothing (see below).


What b90-4 fixes: Right Shift did not open OneConfig in the lobby
----------------------------------------------------------------
OneConfig does not open its screen at once. It waits for one "frame
finished" signal, which it sends from a hook on the moment Minecraft shows
a finished frame. Webcraft draws the frame in its own method
(web263RenderFrame), and the method OneConfig hooks only calls that one.
So the signal never came and OneConfig never opened, with no error in the
Console. b90-4 points OneConfig's hook at Webcraft's frame method (the
same way Polydium's frame hooks were already moved). OneConfig's own code
runs unchanged.
In the Console you should see this line twice per start (that is normal):
  "[mods] Applied source compatibility port: OneConfig:
   Mixin_FramebufferRenderEvent posts FramebufferRenderEvent ..."
Other OneConfig things that wait for that signal (screens opened from
commands or from other mods' buttons) work again for the same reason.


The first start, step by step
-----------------------------
1. Wait for the OneClient welcome card ("Welcome to ONECLIENT").
2. Press Agree. A setup guide opens ("Let's configure the Look & Feel").
3. Either go through it with Next, or press "Skip setup" at the bottom
   left. (On its first page the bottom-left button is "Skip"; on page 2 it
   is "Back" and "Skip setup".)
4. A small "Tour 1 of 4" box shows at the bottom. Press "Skip tour" or go
   through it.
5. Now press Right Shift: OneConfig opens.
Right Shift does nothing while the welcome card, the setup guide or a
"Got it" card is open. That is how OneClient itself works, not a bug.


"""
open(OUT, 'w', encoding='utf-8', newline='\r\n').write(head + body)
print('wrote', OUT, len(head + body))
