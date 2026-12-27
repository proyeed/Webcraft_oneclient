r"""R010 mkports.py: compile R010\src\<mod>\ and write R010\ports\*.json (one port entry per file).
Entries: original = the class bytes in JJ's mod jar (what Webcraft's webcraftSourcePort matches), ported = R010's class.
Classes that already carry an older port (D/X3) are rebuilt from that port plus R010's change (MethodSwap), and R010's
entry wins because build5 puts R010\ports first."""
import sys, os, json, base64, zipfile, subprocess, shutil, glob
from pathlib import Path
R = Path(__file__).resolve().parent.parent
H = R.parent
M = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
E = H / 'LO1-leftout-mixins' / 'eng90' / 'engine-classes'
LIB = Path(r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries')
ASM = LIB / 'org' / 'ow2' / 'asm'
ASMCP = ';'.join(str(ASM / n / '9.10.1' / (n + '-9.10.1.jar')) for n in ('asm', 'asm-tree'))
BASECP = [str(E / 'port'), str(E),
          str(LIB / 'net/fabricmc/sponge-mixin/0.17.5+mixin.0.8.7/sponge-mixin-0.17.5+mixin.0.8.7.jar'),
          str(H / 'B2-remaining-mods/ports/libs/mixinextras.jar'),
          str(LIB / 'net/fabricmc/fabric-loader/0.20.1/fabric-loader-0.20.1.jar')]
JARS = {'rsls': M / 'rsls-1.3.1.jar', 'ixeris': M / 'Ixeris-4.6.11+26.2-fabric.jar',
        'immediatelyfast': M / 'ImmediatelyFast-Fabric-1.16.5+26.2.jar'}
NAMES = json.loads((R / 'src' / 'names.json').read_text(encoding='utf-8'))  # "mod:class/path" -> entry name
OUT = R / 'ports'; WORK = R / 'work' / 'classes'


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print(' '.join(cmd)[:300]); print(r.stdout, r.stderr); sys.exit(1)
    return r


def entry(name, orig, ported):
    return {'name': name, 'original': base64.b64encode(orig).decode(), 'ported': base64.b64encode(ported).decode(),
            'length': len(orig)}


def older_port(orig):
    """ported bytes of the first older entry (LO1 ports, B90 p1 ports) whose original is orig, or None"""
    b = base64.b64encode(orig).decode()
    dirs = sorted(p for p in (H / 'LO1-leftout-mixins' / 'ports').iterdir() if p.is_dir()) + \
        sorted(p for p in (H / 'B90-beta90' / 'p1' / 'ports').iterdir() if p.is_dir())
    for d in dirs:
        for f in sorted(d.glob('*.json')):
            j = json.loads(f.read_text(encoding='utf-8'))
            for e in (j if isinstance(j, list) else [j]):
                if e.get('original') == b: return base64.b64decode(e['ported']), f.parent.name + '/' + f.name, e['name']
    return None


def main():
    if WORK.exists(): shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    run(['javac', '-nowarn', '-cp', ASMCP, '-d', str(R / 'work' / 'tools'), str(R / 'tools' / 'MethodSwap.java')])
    for f in OUT.glob('R010-*.json'): f.unlink()
    n = 0
    for mod, jar in JARS.items():
        src = glob.glob(str(R / 'src' / mod / '**' / '*.java'), recursive=True)
        if not src: continue
        LW = LIB / 'org' / 'lwjgl'  # compile-only LWJGL API jars (Webcraft provides these classes itself)
        cp = ';'.join(BASECP + [str(jar), str(LW / 'lwjgl/3.4.3/lwjgl-3.4.3.jar'), str(LW / 'lwjgl-glfw/3.4.1/lwjgl-glfw-3.4.1.jar'),
                                str(LW / 'lwjgl-sdl/3.4.3/lwjgl-sdl-3.4.3.jar')])
        run(['javac', '--release', '21', '-proc:none', '-nowarn', '-cp', cp, '-d', str(WORK / mod)] + src)
        z = zipfile.ZipFile(jar)
        for p in glob.glob(str(WORK / mod / '**' / '*.class'), recursive=True):
            rel = os.path.relpath(p, WORK / mod).replace('\\', '/')
            key = mod + ':' + rel
            if key not in NAMES: raise SystemExit('no entry name for ' + key)
            orig = z.read(rel); ported = Path(p).read_bytes()
            n += 1; write(key, entry(NAMES[key], orig, ported))
    # method swaps: "mod:class/path" -> {"methods": [[name, desc], ...], "name": entry name}
    swaps = json.loads((R / 'src' / 'swaps.json').read_text(encoding='utf-8'))
    for key, s in swaps.items():
        mod, rel = key.split(':', 1)
        orig = zipfile.ZipFile(JARS[mod]).read(rel)
        old = older_port(orig)
        if not old: raise SystemExit('no older port for ' + key)
        base, where, oldname = old
        tmp = R / 'work' / 'swap'; tmp.mkdir(parents=True, exist_ok=True)
        (tmp / 'base.class').write_bytes(base); (tmp / 'donor.class').write_bytes(orig)
        args = []
        for m in s['methods']: args += m
        run(['java', '-cp', ASMCP + ';' + str(R / 'work' / 'tools'), 'MethodSwap', str(tmp / 'base.class'),
             str(tmp / 'donor.class'), str(tmp / 'out.class')] + args)
        n += 1; write(key, entry(s['name'] + ' [R010 on top of ' + where + ': ' + oldname[:120] + ']', orig,
                                 (tmp / 'out.class').read_bytes()))
    print('wrote', n, 'entries to', OUT)


def write(key, e):
    fn = 'R010-' + key.replace(':', '-').replace('/', '.').replace('$', '_') + '.json'
    (OUT / fn).write_text(json.dumps(e, indent=1), encoding='utf-8')
    print(' ', fn, '|', e['name'][:140])


main()
