"""P90-4: port OneConfig's Mixin_FramebufferRenderEvent to Webcraft's frame body.
OneConfig 1.9.5 posts FramebufferRenderEvent.Start/End from @Inject(method="renderFrame", at=INVOKE GpuSurface.present()V).
Webcraft's Minecraft.renderFrame only wraps Minecraft.web263RenderFrame (the frame body, the same target C6 ported Polydium's
MixinMinecraftPresentThread / MixinFpsLimitMinecraft to), so the events never fire and everything OneConfig queues with
EventDelay.of(FramebufferRenderEvent.End, n, ...) never runs - including ScreenPlatform.display(screen) (delay 1 frame),
which is how Right Shift / OneConfigUI.open() shows the OneConfig screen.
The port renames the @Inject method value only (constant-pool Utf8 "renderFrame" -> "web263RenderFrame"); the handler bodies
and the INVOKE GpuSurface.present()V target are unchanged.
usage: mk-fbevent-port.py OUT.json"""
import sys, zipfile, base64, json, struct
JAR = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\OneConfig-26.2-fabric-1.9.5.jar'
CLS = 'org/polyfrost/oneconfig/internal/mixin/events/Mixin_FramebufferRenderEvent.class'
orig = zipfile.ZipFile(JAR).read(CLS)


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


ported, hits = rewrite(orig, b'renderFrame', b'web263RenderFrame')
assert hits == 1, hits
entry = {'name': "OneConfig: Mixin_FramebufferRenderEvent posts FramebufferRenderEvent Start/End around GpuSurface.present in Webcraft's frame body "
                  'Minecraft.web263RenderFrame (26.2: renderFrame; Webcraft\'s renderFrame only wraps it), so EventDelay work such as '
                  'ScreenPlatform.display (Right Shift opening OneConfig) runs',
         'original': base64.b64encode(orig).decode(), 'ported': base64.b64encode(ported).decode(), 'length': len(orig)}
json.dump(entry, open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('ok', len(orig), '->', len(ported), 'hits', hits)
