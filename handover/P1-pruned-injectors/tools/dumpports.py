r"""Write the ported bytes of the existing dispatch ports to work\existing\*.class and print their webcraft$ strings."""
import json, base64, re, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
P = H + r'\P1-pruned-injectors'
F = [r'B93-3\ports\02-c8\C8-C2ME-MixinChunkRenderingDataPreparer.json',
     r'B90-beta90\p1\ports\02-A2-live\A2-MixinConnectScreen.json',
     r'B90-beta90\p1\ports\02-A2-live\A6-OverlayTweaks-GameRendererMixin.json',
     r'B90-beta90\p1\ports\02-A2-live\A6-PolyPlus-lobby-MixinGameRenderer.json',
     r'B90-beta90\p1\ports\02-A2-live\A6-ShakeTweaks-GameRendererMixin.json']
os.makedirs(P + r'\work\existing', exist_ok=True)
for f in F:
    d = json.load(open(os.path.join(H, f), encoding='utf-8')); d = d if isinstance(d, list) else [d]
    b = base64.b64decode(d[0]['ported'])
    n = os.path.basename(f)[:-5]
    open(P + r'\work\existing\%s.class' % n, 'wb').write(b)
    print(n, sorted(set(x.decode('latin1') for x in re.findall(rb'webcraft\$[\x21-\x7e]*', b))))
