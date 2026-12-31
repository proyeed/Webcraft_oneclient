"""FRZ2: write ports/FRZ2-ports.json (reapply.py format {original, ported, length, name}). Original read from JJ's jar (testpack-jj)."""
import base64, json, os, hashlib, zipfile
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
jar = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\testpack-jj\mods\moreculling-fabric-26.3-1.9.2.jar'
o = zipfile.ZipFile(jar).read('ca/fxco/moreculling/mixin/models/cullshape/BlockStateBase_cullShapeMixin.class')
assert o == open(os.path.join(D, 'classes', 'moreculling-BlockStateBase_cullShapeMixin-original.class'), 'rb').read()
p = open(os.path.join(D, 'classes', 'moreculling-BlockStateBase_cullShapeMixin-frz2.class'), 'rb').read()
name = ("More Culling: BlockStateBase_cullShapeMixin.moreculling$initCustomCullingShape first calls the 26.3 API "
        "asState().getFaceOcclusionShape(DOWN), which builds Webcraft's lazily filled occlusionShapesByFace (web263LazyCache) as "
        "initCache() does on a PC, so the mod's @Shadow copy of that array is never null (FRZ2: was 'Array access on null' in "
        "moreculling$getFaceCullingShape -> ReportedException 'Tesselating block in world' every frame in the lobby)")
out = [{'original': base64.b64encode(o).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(o), 'name': name}]
os.makedirs(os.path.join(D, 'ports', 'FRZ2'), exist_ok=True)
fp = os.path.join(D, 'ports', 'FRZ2', 'FRZ2-ports.json'); json.dump(out, open(fp, 'w', encoding='utf-8'), indent=0)
print('original', len(o), hashlib.sha256(o).hexdigest().upper(), 'ported', len(p), hashlib.sha256(p).hexdigest().upper())
print(fp, hashlib.sha256(open(fp, 'rb').read()).hexdigest().upper(), os.path.getsize(fp))
