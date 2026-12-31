"""Task C build: Polydium ports on v30 (stock beta.70 + D recipes + v29 ports minus the Polydium switch-offs).
usage: c-build.py <tag> [--no-a]     -> outputs\C-<tag>.html
Steps: javac src -> classes; one entry per compiled class that exists in the Polydium jar (names in NAMES);
ports dirs: A's 25 entries first (they supersede v29 ones), then v29 minus every Polydium 'left out' entry, then C's;
recipes: D's 010 with the two Polydium clauses taken out of tr-mixin-config-filter, D's 020.
Run it through locked.py (it repacks the HTML)."""
import sys, os, json, glob, base64, zipfile, subprocess, shutil
W = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work'
C = W + '\\webcraft-C'
OUT = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\outputs'
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
A = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A-oneclient-ui'
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
JAR = M + r'\polydium-1.4.25+26.2.jar'
LIBS = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods\ports\libs'
CP = ';'.join([C + '\\engine-classes',
               r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\net\fabricmc\sponge-mixin\0.17.5+mixin.0.8.7\sponge-mixin-0.17.5+mixin.0.8.7.jar',
               LIBS + r'\mixinextras.jar', JAR,
               r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\net\fabricmc\fabric-loader\0.20.1\fabric-loader-0.20.1.jar'])
NAMES = json.load(open(C + '\\tools\\names.json', encoding='utf-8'))  # class path -> entry name


def compile_src():
    # stubs\: compile-only copies of Polydium interfaces as Webcraft's translator presents them (blaze3d render
    # types renamed to renderpearl); they are never packaged
    stubs = glob.glob(C + r'\stubs\**\*.java', recursive=True)
    if os.path.isdir(C + '\\stub-classes'): shutil.rmtree(C + '\\stub-classes')
    if stubs:
        r = subprocess.run(['javac', '--release', '21', '-proc:none', '-nowarn', '-cp', CP, '-d', C + '\\stub-classes'] + stubs, capture_output=True, text=True)
        if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
    srcdir = C + r'\src'
    if os.environ.get('DIAG_SRC'):  # diagnostic builds only: overlay files from src-diag on top of src
        if not sys.argv[1].startswith('diag'): raise SystemExit('DIAG_SRC only for diag-* tags')
        merged = C + r'\src-merged'
        if os.path.isdir(merged): shutil.rmtree(merged)
        shutil.copytree(srcdir, merged); shutil.copytree(C + r'\src-diag', merged, dirs_exist_ok=True); srcdir = merged
    src = glob.glob(srcdir + r'\**\*.java', recursive=True)
    if os.path.isdir(C + '\\classes'): shutil.rmtree(C + '\\classes')
    r = subprocess.run(['javac', '--release', '21', '-proc:none', '-nowarn', '-cp', C + '\\stub-classes;' + CP, '-d', C + '\\classes'] + src, capture_output=True, text=True)
    if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
    print('compiled', len(src), 'sources')
    run_edits()


ASM = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\ow2\asm'
ASMCP = ASM + r'\asm\9.10.1\asm-9.10.1.jar;' + ASM + r'\asm-tree\9.10.1\asm-tree-9.10.1.jar;' + ASM + r'\asm-commons\9.10.1\asm-commons-9.10.1.jar'


def run_edits():
    """bytecode edits: edits\\*.spec, first lines '#class <path in jar>' and '#name <entry name>'"""
    r = subprocess.run(['javac', '-nowarn', '-cp', ASMCP, '-d', C + r'\tools\fc', C + r'\tools\PortEdit.java'], capture_output=True, text=True)
    if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
    z = zipfile.ZipFile(JAR); n = 0
    for spec in sorted(glob.glob(C + r'\edits\*.spec')):
        head = {l.split(None, 1)[0][1:]: l.split(None, 1)[1].strip() for l in open(spec, encoding='utf-8') if l.startswith('#class ') or l.startswith('#name ')}
        rel = head['class']; NAMES[rel] = head['name']
        out = C + '\\classes\\' + rel.replace('/', '\\')
        if os.path.exists(out): raise SystemExit('both a Java rewrite and an edit spec for ' + rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        tmp = C + r'\tools\fc\in.class'; open(tmp, 'wb').write(z.read(rel))
        r = subprocess.run(['java', '-cp', ASMCP + ';' + C + r'\tools\fc', 'PortEdit', tmp, out, spec], capture_output=True, text=True)
        if r.returncode: print(os.path.basename(spec), r.stdout, r.stderr); sys.exit(1)
        n += 1
    print('edited', n, 'classes')


def c_entries():
    z = zipfile.ZipFile(JAR); have = set(z.namelist()); out = []
    for p in glob.glob(C + r'\classes\**\*.class', recursive=True):
        rel = os.path.relpath(p, C + '\\classes').replace('\\', '/')
        if any(rel.endswith('/' + d + '.class') for d in os.environ.get('DIAG_OFF', '').split(',') if d):
            print('  diag: C port left out for', rel); continue
        if rel not in have: raise SystemExit('compiled class not in the Polydium jar: ' + rel)
        if rel not in NAMES: raise SystemExit('no entry name for ' + rel)
        orig = z.read(rel); port = open(p, 'rb').read()
        out.append({'original': base64.b64encode(orig).decode(), 'ported': base64.b64encode(port).decode(), 'length': len(orig), 'name': NAMES[rel]})
    return out


def main():
    tag = sys.argv[1]; with_a = '--no-a' not in sys.argv
    compile_src()
    stage = C + '\\stage'
    if os.path.isdir(stage): shutil.rmtree(stage)
    for d in ('a', 'v29', 'c', 'recipes'): os.makedirs(stage + '\\' + d)
    if with_a: shutil.copy(A + r'\ports\A-source-ports.json', stage + r'\a\A-source-ports.json')
    v29 = json.load(open(D + r'\ports\000-v29-ports.json', encoding='utf-8'))
    # DIAG_OFF=MixinA,MixinB keeps those v28 switch-offs: diagnostic builds only (C-diag-*), never handed over
    diag = [x for x in os.environ.get('DIAG_OFF', '').split(',') if x]
    if diag and not tag.startswith('diag'): raise SystemExit('DIAG_OFF only for diag-* tags')
    keep = [e for e in v29 if not (e['name'].startswith('Polydium: ') and ' left out (' in e['name'] and
                                   not any(e['name'].startswith('Polydium: ' + d + ' ') or e['name'].startswith('Polydium: ' + d.split('/')[-1] + ' ') or ('/' + d + ' ') in e['name'] for d in diag))]
    print('v29 entries', len(v29), 'kept', len(keep), 'dropped Polydium switch-offs', len(v29) - len(keep))
    json.dump(keep, open(stage + r'\v29\000-v29-ports-C.json', 'w'), separators=(',', ':'))
    ce = c_entries(); json.dump(ce, open(stage + r'\c\C-entries.json', 'w'), indent=0)
    json.dump(ce, open(C + r'\ports\C-entries.json', 'w'), indent=0)
    print('C entries', len(ce))
    corig = {e['original'] for e in ce}
    for e in keep:
        if e['original'] in corig: print('  C supersedes v29 entry:', e['name'])
    rec = json.load(open(D + r'\recipes\010-v29-hooks.json', encoding='utf-8'))
    for r in rec:
        if r['id'] == 'tr-mixin-config-filter':
            s = r['replacement']; n0 = len(s)
            for clause in json.load(open(C + r'\recipes\filter-clauses-removed.json', encoding='utf-8')):
                if clause not in s: raise SystemExit('clause not found in tr-mixin-config-filter')
                s = s.replace(clause, '')
            r['replacement'] = s; print('tr-mixin-config-filter: removed', n0 - len(s), 'chars (Polydium clauses)')
    json.dump(rec, open(stage + r'\recipes\010-v29-hooks-C.json', 'w'), indent=1)
    shutil.copy(stage + r'\recipes\010-v29-hooks-C.json', C + r'\recipes\010-v29-hooks-C.json')
    out = OUT + '\\C-%s.html' % tag
    cmd = ['python', D + r'\tools\reapply.py', OUT + r'\D-webcraft-26.3.3-beta.70.html', out,
           '--recipes', stage + r'\recipes\010-v29-hooks-C.json', '--recipes', D + r'\recipes\020-updater-off.json']
    if with_a: cmd += ['--ports', stage + '\\a']
    # C before v29: a C entry with the same original as a v29 entry (e.g. Codex's MixinInitialScreensProfile port) wins
    cmd += ['--ports', stage + '\\c', '--ports', stage + '\\v29', '--gpu', D + r'\gpu-relocations.json', '--tag', 'C' + tag]
    env = dict(os.environ); env['PATH'] = r'C:\Users\JJ\AppData\Local\Kiro-Cli' + ';' + env['PATH']
    sys.exit(subprocess.call(cmd, env=env))


if __name__ == '__main__':
    main()
