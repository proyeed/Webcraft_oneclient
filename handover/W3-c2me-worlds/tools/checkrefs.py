"""Check that every Minecraft member a ported class calls or reads exists in Webcraft's 26.3 classes.
Usage: python checkrefs.py <port.class> [...]   (prints MISSING lines; 26.2 names the translator renames show as MISSING too)"""
import sys, os, re, subprocess, functools
E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30'

def path(cls):
    for base in ('port/' + cls, cls):
        p = os.path.join(E, base.replace('/', os.sep) + '.class')
        if os.path.exists(p): return p
    return None

@functools.lru_cache(None)
def members(cls):
    p = path(cls)
    if not p: return None
    out = subprocess.run(['javap', '-p', '-s', p], capture_output=True, text=True, errors='replace').stdout.splitlines()
    names, supers = set(), []
    for i, l in enumerate(out):
        m = re.search(r'(class|interface) (\S+)(?: extends ([^{]+?))?(?: implements ([^{]+))? \{', l)
        if m and not supers:
            for g in (m.group(3), m.group(4)):
                if g: supers += [s.strip().split('<')[0].replace('.', '/') for s in g.split(',')]
        if l.strip().startswith('descriptor:') and i > 0:
            decl = out[i - 1]
            n = re.search(r'([\w$<>]+)\(', decl)
            name = n.group(1).split('.')[-1] if n else decl.strip().rstrip(';').split(' ')[-1]
            if n and name == cls.split('/')[-1].replace('$', '.').split('.')[-1]: name = '<init>'
            names.add((name, l.strip().split(' ', 1)[1]))
    return names, supers

def has(cls, name, desc, seen=None):
    seen = seen or set()
    if cls in seen: return False
    seen.add(cls)
    m = members(cls)
    if m is None: return cls.startswith('java/')
    if (name, desc) in m[0] or any(n == name and (d == desc or desc is None) for n, d in m[0]): return True
    return any(has(s, name, desc, seen) for s in m[1] + ['java/lang/Object'])

for f in sys.argv[1:]:
    out = subprocess.run(['javap', '-c', '-p', f], capture_output=True, text=True, errors='replace').stdout
    bad = set()
    for kind, owner, name, desc in re.findall(r'// (Method|InterfaceMethod|Field) ([\w/$]+)\.("?[\w$<>]+"?):(\S+)', out):
        if not owner.startswith(('net/minecraft/', 'com/mojang/')): continue
        name = name.strip('"')
        if path(owner) is None: bad.add(f'class {owner}')
        elif not has(owner, name, desc if kind != 'Field' else None): bad.add(f'{owner}.{name}:{desc}')
    print(os.path.basename(f), 'OK' if not bad else '')
    for b in sorted(bad): print('   MISSING', b)
