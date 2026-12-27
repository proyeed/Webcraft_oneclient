import os
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-13-WHAT-TO-TEST.txt'
prev = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-12-WHAT-TO-TEST.txt'
head = r'''Webcraft v31 preview b93-13 (Webcraft 26.3.3-beta.93, all 140 mods) - what to test
Files: webcraft-v31-preview-b93-13.html and webcraft-v31-preview-b93-13-lithium.html (same code, different cache name)
b93-13 = b93-12 + two fixes from other chats:
  - NET1 (recipe 280 + 1 port): PolyPlus's online features (status, panorama download, terms) now use the
    browser's own fetch instead of a desktop network library that cannot run in a browser.
  - LAG1 (recipes 282, 283): a [LAG1] Console line every 10 s about frame times, and mod DEBUG lines go to a
    separate log (__webcraftDebugLog.dump() in the Console prints them) so the Console isn't flooded.
Nothing turns a mod, mixin or port off. Static checks only: not opened in a browser yet.

FIRST CHECK: PICTURE AND SPEED (Lithium copy; F12 > Console, gear > "Preserve log"; don't resize yet)
1. In the lobby: does the player / a block still look squished? Does it still feel like 1 FPS?
2. Console filter  B93-12  : copy the first 3 "[B93-12] view: ..." lines (one every 10 s).
3. Resize the Chrome window a little (or F11 twice), then copy the next "[B93-12] view:" line, and say whether the
   squish or the slowness changed.
4. Console filter  LAG1  : copy the [LAG1] lines from the lobby, a menu and (if you can) a server. Note
   "canvas updates" vs "GPU tasks" and the "long frames ... top script" part.
   (Both the [B93-12] and the [LAG1] line count frames that reach the canvas, each in its own way; they should
   give about the same number.)
5. Optional, for the next fix: open the file with ?spikelog=50&frameprobe after .html, e.g.
   ...webcraft-v31-preview-b93-13-lithium.html?spikelog=50&frameprobe, and copy a few "[26.3-web] spike ..." lines.

SECOND CHECK: POLYPLUS ONLINE LINES (Console)
- filter  NET1  : expected "[net] NET1 BrowserFetch GET https://status.polyfrost.org/index.json -> HTTP 200"
  and the panorama zip from cdn.modrinth.com "-> HTTP 200".
- A "tos.json ... failed: TypeError: Failed to fetch" line together with Chrome's red CORS line is expected
  (that server does not allow browser requests).
- filter  Closeable.close  : expected none.

THIRD CHECK: icons (b93-12's second check), Right Shift opens OneConfig, then F5 once and the lobby comes back.

THEN: b93-12's checklist and the older ones, below, unchanged.
===== v31-preview-b93-12-WHAT-TO-TEST.txt =====
'''
open(OUT, 'w', encoding='utf-8').write(head + open(prev, encoding='utf-8', errors='replace').read())
print(OUT, os.path.getsize(OUT))
