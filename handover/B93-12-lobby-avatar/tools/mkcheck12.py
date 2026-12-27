import os
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-12-WHAT-TO-TEST.txt'
prev = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-11-WHAT-TO-TEST.txt'
head = r'''Webcraft v31 preview b93-12 (Webcraft 26.3.3-beta.93, all 140 mods) - what to test
Files: webcraft-v31-preview-b93-12.html and webcraft-v31-preview-b93-12-lithium.html (same code, different cache name)
b93-12 = b93-11 + two changes:
  - recipe 272: a small XML reader now comes with the page (webcraft-xml-dom.jar, like the AWT stand-ins in b93-10).
    Webcraft's browser Java has no XML parser, so PolyCompose could not read any of OneClient's SVG icons. That is
    why the buttons were empty boxes (the one next to the list icon top right, and the one next to your name card
    bottom left). It parses all 376 SVG/XML files in your 140 mods exactly like desktop Java does.
  - recipe 271: one Console line every 10 seconds about the picture size and the frame rate, for the squish and
    the "60 FPS but feels like 1 FPS" problem. We could not find that cause from the code alone, so this line is
    the data for the fix.
Nothing turns a mod, mixin or port off. Static checks only: not opened in a browser yet.

FIRST CHECK: THE PICTURE (squish and real frame rate). Use the Lithium copy, as before.
1. F12 > Console, gear > tick "Preserve log". Open webcraft-v31-preview-b93-12-lithium.html. Don't resize the window.
2. In the lobby, look at your player and a block. Is the player still short and wide? Is a block face a square or
   a flat rectangle? Compare with a screenshot from OneClient on a normal PC if you have one.
3. Console filter  B93-12  : after the menu shows, a line comes every 10 s:
     [B93-12] view: canvas backing WxH, CSS WxH, devicePixelRatio D, Webcraft pixel ratio R | Window framebuffer
     WxH, screen WxH, GUI scale G | aspect backing A CSS B framebuffer C | last 10 s: game N FPS, browser frames F,
     frames that drew to the canvas P (WebGL2 or WebGPU)
   Copy the first 3 of these lines. If the three aspect numbers differ, that is the squish. If "frames that drew
   to the canvas" is about 10 while the game says 60 FPS, that is the "feels like 1 FPS".
4. Then resize the Chrome window a little (or press F11 twice) and copy the next [B93-12] view line. Say whether
   the squish and the slowness change after the resize.
5. Also filter  graphics:  and copy the "[26.3-web] graphics: ..." line (WebGPU or WebGL2), and filter
   canvas  for the "[26.3-web] GL ... canvas WxH backing" line.

SECOND CHECK: THE ICONS
1. Console filter  B93-12  : you should see
     [B93-12] Webcraft XML (DOM) stand-in (webcraft-xml-dom.jar, ...) comes with this build: ...
2. Filter  Soft-stubbing unknown class: javax/xml  : expected none.
3. The top-right button next to the list icon, and the box next to your name card bottom left, should now show
   icons. Screenshot both. If a box is still empty, copy any Console line with "svg" or "Svg" in it.

THEN: b93-11's checklist (P1 lines), b93-10's (the lobby draws), and the rest, below, unchanged.
===== v31-preview-b93-11-WHAT-TO-TEST.txt =====
'''
open(OUT, 'w', encoding='utf-8').write(head + open(prev, encoding='utf-8', errors='replace').read())
print(OUT, os.path.getsize(OUT))
