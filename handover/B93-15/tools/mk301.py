"""Recipe 301 (B93-15, S14 F1 part 2): boot slot 6 no longer deletes the Mixin cache DB when a new build opens.
The cache key (translator cache tag = ports + jvm:* recipes, reapply.py REAPPLY_TAG_MODE=jvm) keeps it exact,
and the translator's 8-entry prune (S7-211 a/b) bounds its size. The shader cache is still cleared as before."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-15'
A = ('(__s7seen.indexOf(y)<0?["minecraft-web-shader-cache","minecraft_web263_mxcache"]:["minecraft-web-shader-cache"]).forEach'
     '(function(e){try{indexedDB.deleteDatabase(e)}catch(e){}}),0<=__s7seen.indexOf(y)&&console.info("[S7-211] kept the Mixin cache: this build was opened before")')
R = ('["minecraft-web-shader-cache"].forEach(function(e){try{indexedDB.deleteDatabase(e)}catch(e){}}),'
     'console.info("[B93-15] new build opened: kept the Mixin cache (its keys cover every translator recipe and port, so only matching classes are reused; the 8-entry prune bounds it)"'
     '+(0<=__s7seen.indexOf(y)?"; this build was opened before":""))')
rec = [{"id": "B93-15-F1-keep-mixin-cache-on-new-build", "target": "boot:6", "anchor": A, "replacement": R, "count": 1}]
os.makedirs(H + r'\recipes', exist_ok=True)
p = H + r'\recipes\301-B93-15-F1-keep-mixin-cache-on-new-build.json'
json.dump(rec, open(p, 'w', encoding='utf-8'), indent=1)
print('wrote', p, os.path.getsize(p))
s = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-14\x14L\boot\slot6.bin', encoding='utf-8', errors='replace').read()
print('anchor on b93-14-lithium slot 6: x%d' % s.count(A))
