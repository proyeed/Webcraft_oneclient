# B37: makes v31-preview-b93-37-WHAT-TO-TEST.txt from B36S's b93-36 checklist with exact one-time replacements.
import sys
SRC = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B36S-b93-36-stage\v31-preview-b93-36-WHAT-TO-TEST.txt'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B37-b93-37-build\v31-preview-b93-37-WHAT-TO-TEST.txt'
t = open(SRC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'
def L(s): return s.replace('\n', nl)
R = [
("""Webcraft preview b93-36 (stage build) - what to test
====================================================

This is a stage build. It is not on the Desktop yet. Files:
  C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B36S-b93-36-stage\\build\\webcraft-v31-preview-b93-36s-lithium.html   (try this one first)
  C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B36S-b93-36-stage\\build\\webcraft-v31-preview-b93-36s.html

b93-36 = b93-35 + a message card when the screen would go dark (recipe
790).""",
"""Webcraft preview b93-37 - what to test
======================================

Files (on the Desktop, same bytes as the build folder):
  C:\\Users\\JJ\\Desktop\\Webcraft\\webcraft-v31-preview-b93-37-lithium.html   (try this one first)
  C:\\Users\\JJ\\Desktop\\Webcraft\\webcraft-v31-preview-b93-37.html
  (build copies: C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\B37-b93-37-build\\build\\)

b93-37 = b93-36 + two fixes: the page starts on WebGPU again with Cubes
Without Borders 5.0.1 (recipe 800, WGP1), and the lobby no longer stops
drawing (More Culling port + recipe 801, FRZ2). b93-36 = b93-35 + a message
card when the screen would go dark (recipe 790)."""),
("""What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,
so their changes are listed too)
""",
"""What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,
so their changes are listed too)
- WebGPU with Cubes Without Borders 5.0.1 (new in b93-37, recipe 800):
  with cwb-5.0.1+26.3.jar in the pack, b93-36 failed with
  "WebGpuBackend.createWindow is not for mods", reloaded into WebGL2 and
  then stayed on WebGL2 for every later page in that tab, even after F5.
  b93-37 lets Mojang's own window call through, and clears a WebGPU-failed
  mark left by an older page, so it tries WebGPU again.
- Lobby keeps drawing (new in b93-37, More Culling port + recipe 801): with
  More Culling 1.9.2 the lobby stopped drawing after its first frames
  ("Tesselating block in world", then "FRAME LOOP STOPPED"). You saw it
  after hiding the tab and coming back. More Culling now reads the same
  block-shape data as on a PC, and a JS "null" error no longer turns into a
  second crash.
"""),
("""Please try
1. Cold start:""",
"""Please try
0. WebGPU with your Cubes Without Borders 5.0.1 (new in b93-37): keep
   cwb-5.0.1+26.3.jar in your mods. In the Console filter box type
   "graphics:". During step 1 it must say "graphics: WebGPU - ... ready",
   NOT "WebGL2 forced after a WebGPU failure" and NOT "construction failed:
   ... is not for mods". After F5 (step 3) check the same line again: it
   must still say WebGPU. One "[WGP1] ... runs through ...GpuBackend's
   callable abstract entry" line per load is expected. If you open b93-37
   in a tab that earlier ran b93-36, one "[WGP1] removed the WebGPU-failed
   mark of an earlier page build" line is expected too.
1. Cold start:"""),
("""8. Repeat steps 1-5 with the plain file if you have time.""",
"""8. Tab hidden for a minute (new in b93-37): in the OneClient lobby, switch
   to another tab (or minimize Chrome) for about one minute, then come back.
   The lobby must keep drawing (the 3D scene moves, buttons react, FPS
   about as before). There must be no "Tesselating block in world", no
   "frame attempt ... failed" and no "FRAME LOOP STOPPED" in the Console,
   and no "Cannot use 'in' operator to search for 'Symbol(javaException)'
   in null". Do this once on the Lithium file and once on the plain file.
8b. Repeat steps 0-5 with the plain file if you have time."""),
("""- [S3-leaf] SUSPEND                          0 times
""",
"""- [S3-leaf] SUSPEND                          0 times
- graphics: WebGPU                           once per load (cold and F5)
- [WGP1] ... callable abstract entry         once per load
- "is not for mods"                          0 times (except quoted inside
                                             a "[WGP1] removed ..." line)
- "Tesselating block in world"               0 times
- "FRAME LOOP STOPPED"                       0 times
- [FRZ2]                                     0 times normally; one line
                                             means a JS null error was
                                             caught and wrapped: copy it
"""),
("""- Settings or OneConfig fail after F5:""",
"""- The page starts on WebGL2, or "is not for mods" shows up: copy the
  "graphics:" line and every "[WGP1]" line, and say whether it was the
  cold start or F5.
- The lobby stops drawing after the tab was hidden: copy the first
  "frame attempt ... failed" line and the 20 lines above it.
- Settings or OneConfig fail after F5:"""),
]
for a, b in R:
    a, b = L(a), L(b)
    c = t.count(a)
    if c != 1: sys.exit('anchor count %d: %r' % (c, a[:60]))
    t = t.replace(a, b, 1)
assert 'b93-36s' not in t, 'old file name left'
open(OUT, 'w', encoding='utf-8', newline='').write(t)
print('wrote', OUT, len(t))
