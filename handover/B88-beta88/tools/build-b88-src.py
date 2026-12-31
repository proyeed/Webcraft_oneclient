"""B88 copy of U3's build-v31-src.py: base 13d9d33 (beta.88), own clone and Gradle home. Only BASE, BASE_REPO and W differ."""
"""One-command Webcraft beta.84 source build for v31 (U3).

    python build-v31-src.py --ports DIR --gpu FILE --recipes DIR --out OUT.html [options]

Steps (each runs under a shared browser-lock slot through ulock.py, as the goal's lock rules ask):
  checkout  git worktree of the beta.84 checkout at b6238a8 + the source patch (fresh, or checked if it exists)
  recipes   every recipe id in --recipes must be carried by the source patch (coverage manifest); else stop
  pre       build.py sources, jar, compiler                                   (slot at >=10 GB free)
  link      build.py link --link-memory-mb 8192, Binaryen wasm-opt -O3       (slot at >=12 GB free)
  hooks     engine hook list scripts/mod_engine/mixins.txt: the --hook-patch lines (E5: GuiRenderer.executeDraw),
            then index_hooks.py over the --mods jars (merges, keeps manual lines)    (slot at >=10 GB free)
  modlink   gradle -Pweb263.modEngine=true :target_teavm_263:generateWasmGC (slot at >=12 GB free)
  prepare   scripts/mod_engine/prepare.py                                     (slot at >=10 GB free)
  inject    port entries + GPU relocations into the translator; mixin cache tag = hash(ports, relocations, recipes)
  site      build.py site --mod-engine, then scripts/make_offline.py --formats html   (slot at >=10 GB free)
  out       copy dist/minecraft-26.3-offline-sound.html to --out (and the silent variant next to it)

--from STEP starts at a later step (earlier outputs must exist); --only STEP runs one step.
Tools are the portable ones in this folder (JDK 17, Node 24, Python 3.12, Binaryen 134) plus the installed JDK 25 and
W3's Zig 0.17.1 (read-only). Inputs from JJ's launchers: WU/mcdir (make-mcdir.py), WU/menv (mod engine libraries).
"""
import argparse, glob, hashlib, json, os, shutil, subprocess, sys, time

W = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1'   # B88 copy: U1/U3 tools, read only
BASE_REPO = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\src'   # B88 clone (b84 + b88 branches)
BASE = '13d9d33'   # Release 26.3.3-beta.88 (#149)
TOOLS = os.path.join(W, 'tools')
PY = os.path.join(TOOLS, 'py312', 'tools', 'python.exe')
JDK17 = os.path.join(TOOLS, 'jdk-17.0.21.1+2')
JDK25 = r'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot'
NODE = os.path.join(TOOLS, 'node-v24.24.0-win-x64')
BINARYEN = os.path.join(TOOLS, 'binaryen-version_134.a')
ZIG = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\toolchain\zig-x86_64-windows-0.17.1\zig.exe'
MCDIR = os.path.join(W, 'mcdir')
MENV = os.path.join(W, 'menv')
GRADLE_HOME = os.path.join(BASE_REPO, 'build', 'gradle-home')
TRANSLATOR = 'target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js'
STEPS = ['checkout', 'recipes', 'pre', 'link', 'hooks', 'modlink', 'prepare', 'inject', 'site', 'out']
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'  # JJ's 140 jars (read only)


def env_for():
    e = dict(os.environ, JAVA_HOME=JDK17, JDK17_HOME=JDK17, JDK25_HOME=JDK25, PYTHONUTF8='1',
             GRADLE_USER_HOME=GRADLE_HOME, BINARYEN=BINARYEN)
    e['PATH'] = os.pathsep.join([NODE, os.path.join(BINARYEN, 'bin'), os.path.join(JDK17, 'bin'), e['PATH']])
    e.pop('JAVA_TOOL_OPTIONS', None)
    return e


def log(msg):
    print('[%s] %s' % (time.strftime('%H:%M:%S'), msg), flush=True)


def run(cmd, cwd=None, env=None):
    log('+ ' + ' '.join(map(str, cmd)))
    rc = subprocess.call([str(c) for c in cmd], cwd=cwd, env=env)
    if rc: raise SystemExit('step failed (rc %d): %s' % (rc, ' '.join(map(str, cmd))))


def locked(tag, gb, cmd, cwd=None, env=None):
    """Run cmd in a free browser-lock slot (ulock.py: waits for >= gb GB free, writes ' pid=<N>', stop rule)."""
    run([sys.executable, os.path.join(W, 'ulock.py'), tag, str(gb)] + list(cmd), cwd=cwd, env=env)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def git(src, *a, check=True):
    r = subprocess.run(['git', '-C', src] + list(a), capture_output=True, text=True)
    if check and r.returncode: raise SystemExit('git %s: %s' % (' '.join(a), r.stderr.strip()))
    return r


def step_checkout(a):
    patch = a.patch
    if not os.path.isdir(a.src):
        git(BASE_REPO, 'worktree', 'add', '--detach', a.src, BASE)
        git(a.src, 'apply', '--whitespace=nowarn', patch)
        log('worktree %s = %s + %s' % (a.src, BASE, os.path.basename(patch)))
        return
    if git(a.src, 'rev-parse', 'HEAD').stdout.strip()[:7] != BASE:
        raise SystemExit('%s is not at %s' % (a.src, BASE))
    # the translator is rewritten by `inject`; put back the patch's version so injection starts clean
    git(a.src, 'checkout', '--', TRANSLATOR)
    git(a.src, 'apply', '--whitespace=nowarn', '--include=' + TRANSLATOR, patch)
    r = git(a.src, 'apply', '--check', '--reverse', '--whitespace=nowarn', patch, check=False)
    if r.returncode: raise SystemExit('worktree %s does not hold exactly %s: %s' % (a.src, patch, r.stderr.strip()))
    log('worktree %s holds %s' % (a.src, os.path.basename(patch)))


def recipe_ids(folder):
    out = []
    for f in sorted(glob.glob(os.path.join(folder, '*.json'))):
        out += [(os.path.basename(f), r['id']) for r in json.load(open(f, encoding='utf-8'))]
    return out


def recipes_hash(folder):
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(folder, '*.json'))):
        h.update(os.path.basename(f).encode()); h.update(open(f, 'rb').read())
    return h.hexdigest()


def step_recipes(a):
    cov = json.load(open(a.coverage, encoding='utf-8'))['recipes']
    ids = recipe_ids(a.recipes)
    missing = [(f, i) for f, i in ids if i not in cov]
    if missing:
        raise SystemExit('the source patch does not carry %d recipe(s) of %s; write them into the patch and the coverage '
                         'manifest first: %s' % (len(missing), a.recipes, missing))
    extra = sorted(set(cov) - {i for _, i in ids})
    log('recipes: all %d ids in %s are carried by %s%s' % (len(ids), a.recipes, os.path.basename(a.patch),
                                                           ('; patch also carries ' + ', '.join(extra)) if extra else ''))


def build_py(a, *args):
    return [PY, 'build.py'] + list(args) + ['--minecraft-dir', MCDIR]


def step_pre(a):
    e = env_for()
    for s in ('sources', 'jar', 'compiler'):
        locked('v31-' + s, 10, build_py(a, s, *(['--source-workers', '1'] if s == 'sources' else [])), cwd=a.src, env=e)


def step_link(a):
    locked('v31-link', 12, build_py(a, 'link', '--link-memory-mb', str(a.link_mb)), cwd=a.src, env=env_for())


def step_hooks(a):
    rel = 'scripts/mod_engine/mixins.txt'
    mx = os.path.join(a.src, rel)
    git(a.src, 'checkout', '--', rel)  # start from the repo's list on every run
    lines = open(mx, encoding='utf-8').read().splitlines()
    added = []
    for p in a.hook_patch:
        for l in open(p, encoding='utf-8').read().splitlines():
            if l.startswith('+mixin ') and l[1:] not in lines:
                lines.append(l[1:]); added.append(l[1:])
    head = [l for l in lines if not l.startswith('mixin ')]
    rules = sorted({l for l in lines if l.startswith('mixin ')})
    open(mx, 'w', encoding='utf-8', newline='\n').write('\n'.join(head + rules) + '\n')
    log('hook patch lines added: %s' % (added or 'none (already present)'))
    if a.mods:
        jars = sorted(glob.glob(os.path.join(a.mods, '*.jar')))
        table = a.hook_table or os.path.join(a.src, 'target_teavm_263', 'build', 'mod-engine', 'engine-table.json')
        if not os.path.isfile(table):
            raise SystemExit('index_hooks needs an engine table from an earlier mod-engine link: ' + table)
        before = set(open(mx, encoding='utf-8').read().splitlines())
        cmd = [PY, 'scripts/mod_engine/index_hooks.py', '--jdk', JDK25, '--mixin-libs', os.path.join(MENV, 'mixinlibs'),
               '--table', table] + jars
        locked('v31-hooks', 10, cmd, cwd=a.src, env=env_for())
        new = sorted(set(open(mx, encoding='utf-8').read().splitlines()) - before)
        lst = os.path.join(a.src, 'build', 'v31-hook-rules-added.txt')
        os.makedirs(os.path.dirname(lst), exist_ok=True)
        open(lst, 'w', encoding='utf-8').write('\n'.join(added + new) + '\n')
        log('index_hooks over %d jars: %d new hook rules (all added rules in %s)' % (len(jars), len(new), lst))


def step_modlink(a):
    e = env_for(); e['JAVA_TOOL_OPTIONS'] = '-Xss32m'
    cmd = [os.path.join(a.src, 'gradlew.bat'), '--no-daemon', '--console=plain',
           '-Dmaven.repo.local=' + os.path.join(a.src, 'build', 'teavm', 'maven'),
           '-Porg.gradle.java.installations.paths=%s,%s' % (JDK17, JDK25),
           '-Pgame263.reconstructedJar=' + os.path.join(a.src, 'build', 'client-26.3-patched.jar'),
           '-Pweb263.linkMemoryMb=%d' % a.link_mb, '-Pweb263.modEngine=true', ':target_teavm_263:generateWasmGC']
    locked('v31-modlink', 12, cmd, cwd=a.src, env=e)


def step_prepare(a):
    cmd = [PY, '-I', 'scripts/mod_engine/prepare.py', '--jdk', JDK25,
           '--jar', os.path.join(MCDIR, 'versions', '26.3', '26.3.jar'),
           '--libraries', os.path.join(MENV, 'gamelibs'), '--mixin-libs', os.path.join(MENV, 'mixinlibs'),
           '--fabric-api', os.path.join(MENV, 'fabric-api-0.169.0+26.3.jar'), '--out', 'build/mod-engine']
    locked('v31-prepare', 10, cmd, cwd=a.src, env=env_for())


def step_inject(a):
    import importlib.util
    spec = importlib.util.spec_from_file_location('inject_ports', os.path.join(W, 'inject-ports.py'))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    # the tag also covers the engine hook list, since a new hook point changes what cached mixin output means
    extra = recipes_hash(a.recipes) + sha256_file(os.path.join(a.src, 'scripts', 'mod_engine', 'mixins.txt'))
    n, g, tag = mod.inject(os.path.join(a.src, TRANSLATOR), a.ports, a.gpu, extra)
    run([os.path.join(NODE, 'node.exe'), '--check', os.path.join(a.src, TRANSLATOR)])
    log('injected %d ports, %d GPU relocations; mixin cache tag %s' % (n, g, tag))
    json.dump({'ports': n, 'gpu': g, 'tag': tag, 'ports_dir': a.ports, 'gpu_file': a.gpu, 'recipes': a.recipes},
              open(os.path.join(a.src, 'build', 'v31-inject.json'), 'w'), indent=1)


def step_site(a):
    e = env_for()
    script = ('import subprocess,sys\n'
              'rc=subprocess.call(%r)\n'
              'rc=rc or subprocess.call(%r)\n'
              'sys.exit(rc)\n') % (build_py(a, 'site', '--fast', '--mod-engine', os.path.join(a.src, 'build', 'mod-engine')),
                                  [PY, 'scripts/make_offline.py', '--web', 'site', '--minecraft-dir', MCDIR,
                                   '--formats', 'html', '--zig', ZIG])
    p = os.path.join(a.src, 'build', 'v31-site.py'); open(p, 'w').write(script)
    locked('v31-site', 10, [PY, p], cwd=a.src, env=e)


def step_out(a):
    dist = os.path.join(a.src, 'dist')
    shutil.copyfile(os.path.join(dist, 'minecraft-26.3-offline-sound.html'), a.out)
    silent = os.path.splitext(a.out)[0] + '-silent.html'
    shutil.copyfile(os.path.join(dist, 'minecraft-26.3-offline-silent.html'), silent)
    log('wrote %s (%d bytes, sha256 %s) and %s' % (a.out, os.path.getsize(a.out), sha256_file(a.out)[:16], silent))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--ports', required=True, help='port-entry folder (reapply.py --ports format; file order = priority)')
    ap.add_argument('--gpu', required=True, help='GPU relocations JSON (e.g. gpu-relocations-C.json, 152 entries)')
    ap.add_argument('--recipes', required=True, help='recipe folder; every id must be carried by --patch')
    ap.add_argument('--out', required=True, help='output single offline HTML (sound); silent variant next to it')
    ap.add_argument('--patch', default=os.path.join(W, 'u1', 'source-patches', 'ALL-u2.patch'))
    ap.add_argument('--coverage', default=os.path.join(W, 'u1', 'source-patches', 'ALL-u2-coverage.json'))
    ap.add_argument('--src', default=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-U2-src', help='worktree to build in')
    ap.add_argument('--hook-patch', action='append',
                    help='hook-list patch for scripts/mod_engine/mixins.txt (+mixin lines); default WU/in3/E5-hook-points.patch')
    ap.add_argument('--mods', default=MODS, help='mod jars for index_hooks.py ("" = skip the scan)')
    ap.add_argument('--hook-table', help='engine-table.json for index_hooks (default: the worktree\'s own from an earlier link)')
    ap.add_argument('--link-mb', type=int, default=8192, help='TeaVM link heap (goal rule: 8192 at >=12 GB free)')
    ap.add_argument('--from', dest='start', choices=STEPS, default='checkout')
    ap.add_argument('--only', choices=STEPS)
    a = ap.parse_args()
    a.hook_patch = [os.path.abspath(p) for p in (a.hook_patch or [os.path.join(W, 'in3', 'E5-hook-points.patch')])]
    for k in ('ports', 'gpu', 'recipes', 'out', 'patch', 'coverage', 'src'): setattr(a, k, os.path.abspath(getattr(a, k)))
    if a.patch.startswith(r'C:\Users\JJ\Documents'):  # git cannot open files under Documents on this PC
        tmp = os.path.join(os.path.dirname(BASE_REPO), 'sp', os.path.basename(a.patch))
        os.makedirs(os.path.dirname(tmp), exist_ok=True); shutil.copyfile(a.patch, tmp); a.patch = tmp
    steps = [a.only] if a.only else STEPS[STEPS.index(a.start):]
    t0 = time.time()
    for s in steps:
        log('== ' + s); globals()['step_' + s](a)
    log('done in %.1f min' % ((time.time() - t0) / 60))


if __name__ == '__main__':
    main()

