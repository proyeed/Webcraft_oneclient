"""Extract Webcraft beta.70's engine classes (p-engine-classes chunk of webcraft-v30.html) into
webcraft-W\\engine-classes-v30 (for javap, javac and the W ports' checks). Uses task D's wc.py (read-only)."""
import sys, os, subprocess
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\tools')
from wc import Html
W = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W'
h = Html(r'C:\Users\JJ\Desktop\Webcraft\webcraft-v30.html')
print('version', h.meta('webcraft-version'), [k for k in h.spans if k.startswith('p-')])
raw = h.raw('p-engine-classes')
print('p-engine-classes', len(raw), raw[:8])
open(os.path.join(W, 'engine-classes-v30.wcp'), 'wb').write(raw)
