"""Write v31-preview-b90-6-WHAT-TO-TEST.txt: b90-6 header, then the b90-5 checklist with file names moved to b90-6."""
import os
SRC = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-5-WHAT-TO-TEST.txt'
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-6-WHAT-TO-TEST.txt'
assert not os.path.exists(OUT)
old = open(SRC, encoding='utf-8').read()
body = old[old.index('The first start, step by step'):]
for a, b in [('webcraft-v31-preview-b90-5-lithium.html', 'webcraft-v31-preview-b90-6-lithium.html'),
             ('webcraft-v31-preview-b90-5.html', 'webcraft-v31-preview-b90-6.html'),
             ('or b90-5 may give up', 'or b90-6 may give up'), ('AFTER b90-5 works', 'AFTER b90-6 works'),
             ('something b90-5 did not, go back to b90-5', 'something b90-6 did not, go back to b90-6')]:
    body = body.replace(a, b)
head = """Webcraft v31 PREVIEW b90-6 on beta.90 - what is new and your test checklist
===========================================================================

File: webcraft-v31-preview-b90-6.html (in this folder). Built on Webcraft
beta.90, auto-update off. Your b88 and b90-1 to b90-5 files are not changed.

IMPORTANT: b90-6 has NOT run in a browser yet. You are the first tester.
Kiro only checked it without a browser: it built cleanly (every fix applied,
no script errors) and every changed mod class matches your mod files.
b90-5 is the last build Kiro saw start in a browser (lobby + OneConfig).
If b90-6 does not reach the OneClient lobby, go back to b90-5 and tell Kiro.


What b90-6 adds on top of b90-5
-------------------------------
1. Terrain fix for C2ME (the in-world task's work):
   - C2ME's background workers now get time to run in the browser (before,
     they never ran, so no chunk meshes were built).
   - C2ME's chunk builder and its "full update" step now use C2ME's own
     executor, the way they do on desktop.
   - A small Webcraft bug that crashed every frame ("for is not iterable")
     on beta.90 is fixed.
   On a small test set this drew the ground. With all 140 mods the in-world
   task still saw only sky in its last runs, so terrain may still look black
   or like sky. That is known; tell Kiro what you see.
2. Packed Packs: the resource-pack screen should no longer freeze.
3. Polydium: six more of its fixes now load (item quads, entity outlines,
   scissor box, blend state, uniform tracking). They change speed, not looks.


Extra checks for b90-6
----------------------
A. Join Kiro's test server (part 5 below). Look around: do you see ground
   and blocks, or only sky / black? Press F3 and send Kiro the line that
   starts with "C:".
B. Options > Resource Packs: does the Packed Packs screen open and close
   without freezing?
C. Anything that worked in b90-5 and is broken in b90-6.


"""
open(OUT, 'w', encoding='utf-8', newline='\r\n').write(head + body)
print('wrote', OUT, len(head + body))
