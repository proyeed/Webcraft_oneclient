"""Print decompiled 26.2 source of mixin classes. Usage: python src.py <fully.qualified.Name> [...]"""
import sys, os, glob
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\decompiled_src'
for name in sys.argv[1:]:
    rel = name.replace('.', os.sep) + '.java'
    hits = glob.glob(os.path.join(D, '*', 'src', rel)) + glob.glob(os.path.join(D, '_embedded', '**', rel), recursive=True)
    if not hits:
        hits = glob.glob(os.path.join(D, '**', rel), recursive=True)
    print('=====', name, hits[:1])
    if hits:
        print(open(hits[0], encoding='utf-8', errors='replace').read())
