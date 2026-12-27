"""LO1 sa-rf: port mixins that name Minecraft.renderFrame / Minecraft.run to Webcraft's 26.3 frame methods.
Webcraft beta.90's Minecraft.renderFrame(Z)V only calls web263RenderFrame(Z)V (the real frame body) inside a try/catch whose
error path does its own blitFromTexture + present. Injectors at INVOKE GpuSurface.present()V / blitFromTexture in renderFrame
therefore bind to that error path and never run on a normal frame. Webcraft's Minecraft.run() loop calls runFrame()V, which
holds the 26.3 body that 26.2 had inline in run() (RenderSystem.pollEvents is now pollEvents(SDLEventHandler)V).
Each port only rewrites constant-pool Utf8 strings used by the mixin annotations (method / target values); handler bodies are
unchanged. Same technique as P90-4 mk-fbevent-port.py (OneConfig Mixin_FramebufferRenderEvent, checked in run r9).
usage: python mk-rf-ports.py OUTDIR"""
import sys, os, zipfile, base64, json, struct

M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
RF = (b'renderFrame', b'web263RenderFrame', 1)
PORTS = [
    ('LO1-rf-Ixeris-MinecraftMixin.json', 'Ixeris-4.6.11+26.2-fabric.jar', 'me/decce/ixeris/mixins/MinecraftMixin.class',
     [RF, (b'run', b'runFrame', 1),
      (b'Lcom/mojang/blaze3d/systems/RenderSystem;pollEvents()V',
       b'Lcom/mojang/blaze3d/systems/RenderSystem;pollEvents(Lcom/mojang/blaze3d/platform/SDLEventHandler;)V', 1)],
     "Ixeris: MinecraftMixin hooks Webcraft's 26.3 frame methods (26.2 renderFrame -> Minecraft.web263RenderFrame, the frame body "
     "Webcraft's renderFrame wraps: CommandEncoder.submit poll request, 'present' text-input area, windowSurfaceNeedsReconfiguring, "
     "GpuSurface.configure; 26.2 run() RenderSystem.pollEvents()V -> runFrame() RenderSystem.pollEvents(SDLEventHandler)V for "
     "ixeris$replayQueue)"),
    ('LO1-rf-PolyCompose-Mixin_HostFrame.json', 'polycompose-26.2-fabric-3.0.10.jar',
     'org/polyfrost/compose/minecraft/mixin/Mixin_HostFrame.class', [RF],
     "PolyCompose: Mixin_HostFrame posts HostEvents frameStart/frameEnd around GpuSurface.present in Webcraft's frame body "
     "Minecraft.web263RenderFrame (26.2: renderFrame; Webcraft's renderFrame only wraps it and presents only on its error path)"),
    ('LO1-rf-PolyCompose-Mixin_FramePresentHooks.json', 'polycompose-26.2-fabric-3.0.10.jar',
     'org/polyfrost/compose/minecraft/mixin/render/Mixin_FramePresentHooks.class', [RF],
     "PolyCompose: Mixin_FramePresentHooks runs FramePresentHooks before GpuSurface.blitFromTexture in Webcraft's frame body "
     "Minecraft.web263RenderFrame (26.2: renderFrame; Webcraft's renderFrame only wraps it and blits only on its error path)"),
    ('LO1-rf-WalksyLib-PresentMixin.json', 'WalksyLib-2.0.7+26.2.jar',
     'main/walksy/lib/core/mixin/core/render/toast/PresentMixin.class', [RF],
     "WalksyLib: toast PresentMixin composites the deferred top glass layer around GpuSurface.blitFromTexture in Webcraft's frame "
     "body Minecraft.web263RenderFrame (26.2: renderFrame; Webcraft's renderFrame only wraps it and blits only on its error path)"),
]


def rewrite(b, old, new):
    out = bytearray(b[:10]); n = struct.unpack('>H', b[8:10])[0]; i = 10; k = 1; hits = 0
    while k < n:
        t = b[i]
        if t == 1:
            ln = struct.unpack('>H', b[i + 1:i + 3])[0]; s = b[i + 3:i + 3 + ln]
            if s == old: s = new; hits += 1
            out += bytes([1]) + struct.pack('>H', len(s)) + s; i += 3 + ln
        else:
            size = {7: 3, 8: 3, 16: 3, 19: 3, 20: 3, 15: 4, 3: 5, 4: 5, 9: 5, 10: 5, 11: 5, 12: 5, 17: 5, 18: 5, 5: 9, 6: 9}[t]
            out += b[i:i + size]; i += size
            if t in (5, 6): k += 1
        k += 1
    out += b[i:]
    return bytes(out), hits


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    cls_dir = os.path.join(os.path.dirname(os.path.abspath(outdir)), 'src', 'ported')
    for fn, jar, cls, edits, name in PORTS:
        orig = zipfile.ZipFile(os.path.join(M, jar)).read(cls)
        b = orig
        for old, new, want in edits:
            b, hits = rewrite(b, old, new)
            assert hits == want, (cls, old, hits)
        p = os.path.join(cls_dir, cls); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(b)
        entry = {'name': name, 'original': base64.b64encode(orig).decode(), 'ported': base64.b64encode(b).decode(),
                 'length': len(orig)}
        json.dump(entry, open(os.path.join(outdir, fn), 'w', encoding='utf-8'), indent=1)
        print('ok', fn, len(orig), '->', len(b))


main(sys.argv[1])
