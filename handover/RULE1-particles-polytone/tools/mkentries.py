"""RULE1: write ports\\RULE1-ports.json (reapply.py format {original, ported, length, name}). Originals are read from JJ's real jars.
1. Particle Core ParticleGroupCountMixin: @ModifyConstant {16384} -> {1024, 256, 16384}; same handler. Replaces FB3's entry (same original).
2. Polytone ParticleGroupMixin: ported = the jar's own bytes, unchanged. reapply.py keeps the FIRST entry per original, so this entry,
   loaded before B90-beta90\\p1\\ports (09-U1-20-B4), stops B4's rebuild from being applied; the jar mixin then goes through Mixin
   exactly as on JJ's 26.2 PC (it applies, and its require=0 EvictingQueue.create ModifyArg finds 0 targets)."""
import base64, json, os, hashlib, zipfile
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
J = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
pc_orig = zipfile.ZipFile(os.path.join(J, 'particle_core-0.3.3+fix1+26.2.jar')).read('me/fzzyhmstrs/particle_core/mixins/ParticleGroupCountMixin.class')
pt_orig = zipfile.ZipFile(os.path.join(J, 'polytone-fabric-26.2-5.10.2.jar')).read('net/mehvahdjukaar/polytone/mixins/ParticleGroupMixin.class')
assert pc_orig == open(os.path.join(D, 'classes', 'particle_core-ParticleGroupCountMixin-original.class'), 'rb').read()
assert pt_orig == open(os.path.join(D, 'classes', 'polytone-ParticleGroupMixin-original.class'), 'rb').read()
pc_port = open(os.path.join(D, 'classes', 'particle_core-ParticleGroupCountMixin-rule1.class'), 'rb').read()
E = [(pc_orig, pc_port, "Particle Core: ParticleGroupCountMixin.particle_core_modifyParticleMaxCount @ModifyConstant 16384 -> {1024, 256, 16384}: the 26.3 port ParticleGroup's normal (1024) and low-memory (256) queue sizes, so maxParticlesPerSheet sets the queue size in both modes as on a PC; same handler (RULE1, replaces FB3 entry)"),
     (pt_orig, pt_orig, "Polytone: ParticleGroupMixin shipped exactly as in polytone-fabric-26.2-5.10.2.jar (no rebuild; its require=0 EvictingQueue.create ModifyArg matches nothing, as on a 26.2 PC). Overrides the B4 rebuild (RULE1, conductor ruling F9b option A)")]
out = []
for o, p, name in E:
    out.append({'original': base64.b64encode(o).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(o), 'name': name})
    print('original', len(o), hashlib.sha256(o).hexdigest().upper(), 'ported', len(p), hashlib.sha256(p).hexdigest().upper(), '|', name[:60])
fp = os.path.join(D, 'ports', 'RULE1-ports.json'); os.makedirs(os.path.dirname(fp), exist_ok=True)
json.dump(out, open(fp, 'w', encoding='utf-8'), indent=0)
print(fp, 'entries', len(out), 'sha256', hashlib.sha256(open(fp, 'rb').read()).hexdigest().upper(), os.path.getsize(fp), 'bytes')
