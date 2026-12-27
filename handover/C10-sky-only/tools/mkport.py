"""C10: write the GlSubData port entry (original = Polydium jar bytes, ported = C10 class) into the C10 ports folder."""
import base64, json, zipfile, hashlib
from pathlib import Path
C10 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C10-sky-only')
OUT = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c10-b90')
jar = zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
orig = jar.read('org/polyfrost/polydium/client/perf/GlSubData.class')
ported = (C10 / 'work/cls/org/polyfrost/polydium/client/perf/GlSubData.class').read_bytes()
entry = [{
    'original': base64.b64encode(orig).decode(),
    'ported': base64.b64encode(ported).decode(),
    'length': len(orig),
    'name': 'Polydium: GlSubData uploads through the engine when Webcraft does not expose GlBuffer$Direct.dsa: '
            'MAP_WRITE buffers (uniform rings, level projection ring) through GpuBufferSlice.map(false, true) as in '
            'UniformRing.write, others through 26.3 CommandEncoder.writeToBuffer; replaces the mod-side '
            'bind/glBufferSubData/unbind that failed with WebGL "bufferSubData: no buffer" (C10)',
}]
OUT.mkdir(parents=True, exist_ok=True)
for p in (OUT / 'C10-Polydium-GlSubData.json', C10 / 'ports' / 'C10-Polydium-GlSubData.json'):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(entry, indent=1), encoding='utf-8')
    print(p, p.stat().st_size, 'orig sha1', hashlib.sha1(orig).hexdigest(), 'ported', len(ported))
