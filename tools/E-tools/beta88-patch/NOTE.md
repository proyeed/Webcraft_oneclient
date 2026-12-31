# E9 engine patch against beta.88 (Release 26.3.3-beta.88, commit 13d9d339 on github.com/chiikabu/webcraft)

File: E9-hook-points-beta88.patch (git diff, LF). Made from my own sparse clone E-tools\webcraft-b88 (13d9d33 checked out,
core.autocrlf false); `git apply --check -v` there: clean; `node --check` of the patched translator: OK. Not built or run.

Hunks:
1. scripts/mod_engine/mixins.txt @797: `mixin net/minecraft/client/gui/render/GuiRenderer executeDraw` (hook slot; E5).
2. translator planClass (after the split-candidate loop, line ~81538): a split candidate whose original body invokes a
   same-class method that the same transform changed and that the engine cannot reach through a hook (about().never)
   runs whole (beta.70 recipe 095). Logs `[E-095] ... runs whole`.
3. translator after `mixins.arm();` (line ~84620): when the engine's mixin lists name GuiRenderer.executeDrawRange(...II)V
   or executeDraw(Draw,RenderPass)V, the port's executeDrawRange(...,boolean) goes through Mojang's executeDrawRange as
   Mixin changed it (depth clear 0.0 when the flag is set, as the port does), so PolyCompose's splitForGlass wrap and
   kept-mesh drawKept run (beta.70 recipe 096). Logs `[E-096] ...` once.
beta.84 -> beta.88: patches/port263/.../GuiRenderer.json and mixins.txt are byte-identical; the translator changed but all
anchors and names the hunks use (planClass, insnStarts, u2At, aboutMethod never, mixins.arm, rt._engine.mixins lists,
_getCompiledOrNativeMethod, _resolveClassNoInit) are present. The beta.84 file E-tools\beta84-patch\E5-hook-points.patch is
kept as it was.
