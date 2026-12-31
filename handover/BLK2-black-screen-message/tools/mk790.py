# BLK2: writes recipes\790-BLK2-black-screen-message.json from tools\blk2.js.
# usage: python mk790.py [src.js] [out.json]   (defaults: tools\blk2.js -> recipes\790-BLK2-black-screen-message.json)
import json, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1]) if len(sys.argv) > 1 else D / 'tools' / 'blk2.js'
out = Path(sys.argv[2]) if len(sys.argv) > 2 else D / 'recipes' / '790-BLK2-black-screen-message.json'
ANCHOR = '/* CR1 crash-safe Console log (recipe 370).'
code = src.read_text(encoding='utf-8')
assert ANCHOR not in code
rec = [{'id': 'BLK2-790-black-screen-message', 'target': 'inline:webcraft-auth-vault-v1',
        'anchor': ANCHOR, 'replacement': code.rstrip('\n') + '\n' + ANCHOR, 'count': 1}]
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(rec, indent=1, ensure_ascii=True) + '\n', encoding='utf-8')
print('wrote', out, out.stat().st_size, 'bytes')
