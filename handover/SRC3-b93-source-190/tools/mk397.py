"""SRC3 recipe 397: RLD1-396a's engine-wasm signature for the beta.93+190 source-built mod engine (classes263m.wasm).
Same 19-byte shape (global.get frames; i32.const 300; i32.ge_s; br_if 1; global.get failures; i32.const 2; i32.lt_s; br_if 1),
other global indices: 23 fc 9b 0a .. 23 dd f1 04 (release: 23 ed 94 0a .. 23 86 93 05). Applies after RLD1's 396; keeps the
release signature too, so the same page logic works on either engine."""
import json
OLD = '[35,237,148,10,65,172,2,78,13,1,35,134,147,5,65,2,72,13,1]'
NEW = '[35,252,155,10,65,172,2,78,13,1,35,221,241,4,65,2,72,13,1]'
r = [
 {"id": "SRC3-397-rld1-sig-list", "target": "boot:6", "anchor": "var S=" + OLD + ";",
  "replacement": "var SS=[" + OLD + "," + NEW + "],S=SS[0];function findAny(u,v){for(var j=0;j<SS.length;j++){S=SS[j];var r=find(u,v);if(r>=0)return r}return -1}", "count": 1},
 {"id": "SRC3-397-rld1-find-unpatched", "target": "boot:6", "anchor": "var at=find(u,[0xac,0x02]);", "replacement": "var at=findAny(u,[0xac,0x02]);", "count": 1},
 {"id": "SRC3-397-rld1-find-patched", "target": "boot:6", "anchor": "at=find(u,[0x80,0]);", "replacement": "at=findAny(u,[0x80,0]);", "count": 1},
]
json.dump(r, open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\recipes\397-SRC3-rld1-sig-b93-190.json', 'w'), indent=1)
