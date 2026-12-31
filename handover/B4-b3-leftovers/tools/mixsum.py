"""Whole-pack check of mixin counts: declared client mixins of every loaded config vs. the loader's prepared count
("client mixin timing ... (reused 0/N)") and its applied counter, minus left-out and dropped. Read-only.
Usage: python mixsum.py <log>"""
import sys, json, os, re
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
decl = json.load(open(os.path.join(H, 'logs', 'mixdecl.json')))
text = open(sys.argv[1], encoding='utf-8', errors='replace').read()
d = [json.loads(l[5:]) for l in text.splitlines() if l.startswith('EVAL {"errors"')][0]
loaded = set(d.get('configs') or [])
dec = sum(c['declared'] for c in decl if c['config'] in loaded)
m = re.search(r'client mixin timing: .*?\(reused \d+/(\d+)\)', text)
left = len(re.findall(r'Applying Mixin: .* left out', text))
print(f'configs loaded {len(loaded)}, in mixdecl {sum(1 for c in decl if c["config"] in loaded)}')
print(f'declared client mixins (mixins+client) {dec}; loader prepared {m.group(1) if m else "?"}; applied counter {d.get("applied")}; '
      f'left-out lines {left}; dropped {len(d.get("dropped") or [])}')
