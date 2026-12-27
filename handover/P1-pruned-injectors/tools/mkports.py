import zipfile, base64, json, os, hashlib
P = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-pruned-injectors'
z = zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
c = 'org/polyfrost/polydium/mixin/client/perf/sodium/MixinQuadParticleBatchWrite.class'
o = z.read(c); p = open(os.path.join(P, 'work', 'out', c.replace('/', os.sep)), 'rb').read()
name = ("Polydium P1: MixinQuadParticleBatchWrite.polydium$reuseRotatedCorner also wraps 26.3 QuadParticleRenderState.renderVertex's "
        "Vector3f.rotate(Quaternionfc) (vanilla's per-corner rotation, which Sodium's sodium$emitVertices replaces on a PC); "
        "same handler, same 4-corner table, bit-exact with vanilla's rotate; sodium$emitVertices kept in the method list")
os.makedirs(P + r'\ports', exist_ok=True)
fn = P + r'\ports\P1-MixinQuadParticleBatchWrite.json'
json.dump({'name': name, 'original': base64.b64encode(o).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(o)}, open(fn, 'w'))
print(fn, 'original', len(o), hashlib.sha256(o).hexdigest()[:16], 'ported', len(p), hashlib.sha256(p).hexdigest()[:16])
