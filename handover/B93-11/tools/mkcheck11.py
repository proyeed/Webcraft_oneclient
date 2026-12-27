import os
OUT = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-11-WHAT-TO-TEST.txt'
prev = r'C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-10-WHAT-TO-TEST.txt'
head = r'''Webcraft v31 preview b93-11 (Webcraft 26.3.3-beta.93, all 140 mods) - what to test
Files: webcraft-v31-preview-b93-11.html and webcraft-v31-preview-b93-11-lithium.html (same code, different cache name)
b93-11 = b93-10 (bundled AWT stand-ins, alt-tab fix, countdown) + P1's work on the 17 "Pruned" mod patches:
  - one new port: Polydium's particle corner-reuse patch (reuseRotatedCorner) now also hooks 26.3's
    QuadParticleRenderState.renderVertex, the vanilla path Webcraft draws particles with;
  - recipe 250 (P1): Webcraft's pruner no longer prints "Pruned ... incompatible 26.3 injector(s)" for patches that
    Webcraft already runs another way. It now says where each one runs.
Nothing turns a mod, mixin or port off. Static checks only: not opened in a browser yet.

FIRST: do b93-10's first check (the OneClient lobby draws), below. It applies unchanged.

THEN, P1 CHECK (Console, Preserve log on, from page open to the lobby)
1. Filter  Pruned  : expected ONLY ModMenu's line
     [mods] Pruned 1 removed-Realms injector(s) ... adjustRealmsHeight
   (Webcraft has no Realms screen; that one is allowed). If any other "Pruned ... incompatible 26.3" line shows,
   copy it.
2. Filter  [mods] P1:  : expected lines, instead of the old "Pruned" lines, for:
     PolyPlus MixinConnectScreen (3 handlers), PolyPlus lobby MixinGameRenderer (1, polyplus$hideLobbyHand),
     Overlay Tweaks (1), Shake Tweaks (2), C2ME (1, once on the page and once in the server worker),
     and "... MixinSquared hook(s)" lines for GlCommandEncoder (5), BobbySkyFog (1) and CirrusSkyRenderer (1).
   Copy them all.
3. Filter  Polydium P1  : expected one line
     [mods] Applied source compatibility port: Polydium P1: MixinQuadParticleBatchWrite.polydium$reuseRotatedCorner
     also wraps 26.3 QuadParticleRenderState.renderVertex's Vector3f.rotate(Quaternionfc) ...
4. In a world (singleplayer or the test server), look at particles (torch smoke, breaking blocks, rain splashes):
   they should look normal, not stretched or flipped. If they look wrong, say which ones and copy any Console line
   with "Polydium" or "particle".

===== v31-preview-b93-10-WHAT-TO-TEST.txt =====
'''
open(OUT, 'w', encoding='utf-8').write(head + open(prev, encoding='utf-8', errors='replace').read())
print(OUT, os.path.getsize(OUT))
