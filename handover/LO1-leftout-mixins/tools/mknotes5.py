"""Write v31-preview-b90-5-WHAT-TO-TEST.txt: b90-5 header + what changed, then the b90-4 checklist with file names moved to b90-5."""
import os, sys
SRC = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-4-WHAT-TO-TEST.txt'
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-5-WHAT-TO-TEST.txt'
assert not os.path.exists(OUT) or '--force' in sys.argv
old = open(SRC, encoding='utf-8').read()
body = old[old.index('The first start, step by step'):]
for a, b in [('webcraft-v31-preview-b90-4-lithium.html', 'webcraft-v31-preview-b90-5-lithium.html'),
             ('webcraft-v31-preview-b90-4.html', 'webcraft-v31-preview-b90-5.html'),
             ('or b90-4 may give up', 'or b90-5 may give up'),
             ('AFTER b90-4 works', 'AFTER b90-5 works'), ('something b90-4 did not, go back to b90-4', 'something b90-5 did not, go back to b90-5')]:
    body = body.replace(a, b)
RUN = open(os.path.join(os.path.dirname(__file__), 'notes5-run.txt'), encoding='utf-8').read()
head = """Webcraft v31 PREVIEW b90-5 on beta.90 - what is new and your test checklist
===========================================================================

File: webcraft-v31-preview-b90-5.html (in this folder). Built on Webcraft
beta.90, auto-update off. Your b88 and b90-1 to b90-4 files are not changed.
b90-5 = b90-4 (which you can keep using) plus mod fixes so more of each
mod's own code runs. Nothing is switched off to make a line go away.

""" + RUN + """

What b90-5 adds (all "ports": the mod's own code, moved to Minecraft 26.3)
-----------------------------------------------------------------------
- Polydium: its lazy shader-pipeline warm-up, its GPU profiler on render
  passes, its scissor-box dedup and its pipeline-cache reader now apply
  (they were finished on Dec 26 but never made it into a build).
- PolyCompose: its GPU-device reader now applies, and its two frame hooks
  (frame clock / end-of-frame tasks) now run every frame instead of only
  when a frame failed. Watch the OneClient menus for flicker or a frozen
  animation; tell Kiro if you see one.
- WalksyLib: its toast "glass" layer hook runs every frame (same reason).
- Ixeris: its Minecraft frame/event hooks now load and run.
- PolyPlus: its singleplayer permissions hook (open-to-LAN / cheats
  switch) applies to 26.3's method.
- ModernFix: its "load worlds on the reload executor" hook applies to
  Webcraft's Create World screen.
Still listed as "left out" or "pruned" in the Console, on purpose, with the
reason in Kiro's hand-over: Polydium's Vulkan-only tweaks (a browser has no
Vulkan), hooks for mods you don't have (Bobby, Cirrus) or that Webcraft
refuses (Iris, Sodium), and a few Polydium fixes that Minecraft 26.3 now
does by itself.

Extra checks for b90-5
----------------------
A. Singleplayer > Create New World > Create. Does the world load? (Uses
   ModernFix's executor now.)
B. In that world, Escape > Open to LAN (or World Options), switch "Allow
   commands" on, start. Type /time set day. Does it work?
C. OneClient lobby and menus: any flicker, black frame or frozen animation
   that b90-4 did not have?

"""
open(OUT, 'w', encoding='utf-8', newline='\r\n').write(head + body)
print('wrote', OUT, len(head + body))
