r"""ENG1 copy of SRC3's build93-src.py: the same steps, defaults pointed at ENG1's staged tree and combined patch
(190 + FB2 + FB3 + FB5 + S34 = patches\ENG1-engine.patch). Only the 4 default paths changed (marked ENG1).
Webcraft 26.3.3-beta.93 (ace3e3b) source build with ONE Java source patch (S8's 190 fold), for JJ-offline time.
Based on B88's build-b88-src.py (U3's build-v31-src.py), which built beta.84 from source on this PC in 29 min.

    python build93-src.py [--patch P] [--src DIR] [--from STEP | --only STEP]

Steps (each heavy step through U1's ulock.py: waits for the free-RAM slot, logs to U1's locks\lock-events.log):
  checkout  git worktree of ace3e3b at --src + --patch (fresh), or check that --src holds exactly the patch
  pre       build.py sources (1 worker), jar, compiler                        (slot >= 10 GB free; first run ~5.5 min)
  link      build.py link --link-memory-mb 8192 + Binaryen wasm-opt -O3      (slot >= 12 GB free; peak ~11.7 GB)
  modlink   gradlew -Pweb263.modEngine=true :target_teavm_263:generateWasmGC (slot >= 12 GB free; peak ~12.3 GB)
  prepare   scripts/mod_engine/prepare.py (mod engine packs)                 (slot >= 10 GB free; ~3.5 GB)
  site      build.py site --fast --mod-engine build/mod-engine, then scripts/make_offline.py --formats html
                                                                             (slot >= 10 GB free; ~11.2 GB)
  out       copy dist/minecraft-26.3-offline-sound.html to --out
Not run here: U3's recipes/hooks/inject steps. This build is "stock beta.93 + 190", so the engine hook list is the
repo's own (as in the release) and ports/recipes are added afterwards by the normal recipe build (splice_engine.py).
"""
import argparse, os, shutil, subprocess, sys, time, hashlib

W = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1'      # U1 tools, mcdir, menv, ulock.py (read only)
BASE_REPO = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b88-src'        # clone with origin/main fetched (has ace3e3b)
BASE = 'ace3e3b'                                                        # Release 26.3.3-beta.93 (#167)
S9 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage'   # ENG1: output goes to ENG1\build
TOOLS = os.path.join(W, 'tools')
PY = os.path.join(TOOLS, 'py312', 'tools', 'python.exe')
JDK17 = os.path.join(TOOLS, 'jdk-17.0.21.1+2')
JDK25 = r'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot'
NODE = os.path.join(TOOLS, 'node-v24.24.0-win-x64')
BINARYEN = os.path.join(TOOLS, 'binaryen-version_134.a')
ZIG = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\toolchain\zig-x86_64-windows-0.17.1\zig.exe'
MCDIR = os.path.join(W, 'mcdir')
MENV = os.path.join(W, 'menv')
STEPS = ['checkout', 'pre', 'link', 'modlink', 'prepare', 'package', 'out']   # SRC3: 'package' (the release path) replaces 'site'; 'site' kept for --only


def log(m): print('[%s] %s' % (time.strftime('%H:%M:%S'), m), flush=True)


def env_for(src):
    e = dict(os.environ, JAVA_HOME=JDK17, JDK17_HOME=JDK17, JDK25_HOME=JDK25, PYTHONUTF8='1',
             GRADLE_USER_HOME=os.path.join(src, 'build', 'gradle-home'), BINARYEN=BINARYEN)
    e['PATH'] = os.pathsep.join([NODE, os.path.join(BINARYEN, 'bin'), os.path.join(JDK17, 'bin'), e['PATH']])
    e.pop('JAVA_TOOL_OPTIONS', None)
    return e


def run(cmd, cwd=None, env=None):
    log('+ ' + ' '.join(map(str, cmd)))
    rc = subprocess.call([str(c) for c in cmd], cwd=cwd, env=env)
    if rc: raise SystemExit('step failed (rc %d): %s' % (rc, ' '.join(map(str, cmd))))


LOCKS = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'


def test_browser_running():
    # SRC3: a Webcraft test browser = a held test-slot lock or a chrome.exe with a webcraft --user-data-dir
    held = [s for s in ('browser.lock', 'browser2.lock', 'browser3.lock') if os.path.exists(os.path.join(LOCKS, s))]
    r = subprocess.run(['powershell', '-NoProfile', '-Command',
        "@(Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | ? { $_.CommandLine -match 'user-data-dir=[^ ]*webcraft' }).Count"],
        capture_output=True, text=True)
    n = int((r.stdout.strip() or '0').splitlines()[-1])
    return held, n


def locked(tag, gb, cmd, cwd=None, env=None, exclusive=False):
    if exclusive:   # SRC3: heavy steps wait until no test browser runs (the browser test goes first)
        while True:
            held, n = test_browser_running()
            if not held and not n: break
            log('waiting: test locks %s, test chrome processes %d' % (held, n)); time.sleep(60)
    run([sys.executable, os.path.join(W, 'ulock.py'), tag, str(gb)] + list(cmd), cwd=cwd, env=env)


def git(src, *a, check=True):
    r = subprocess.run(['git', '-C', src] + list(a), capture_output=True, text=True)
    if check and r.returncode: raise SystemExit('git %s: %s' % (' '.join(a), r.stderr.strip()))
    return r


def bp(*args): return [PY, 'build.py'] + list(args) + ['--minecraft-dir', MCDIR]


def step_checkout(a):
    if not os.path.isdir(a.src):
        git(BASE_REPO, 'worktree', 'add', '--detach', a.src, BASE)   # full checkout; fetches blobs (network) once
        git(a.src, 'apply', '--whitespace=nowarn', a.patch)
        log('worktree %s = %s + %s' % (a.src, BASE, os.path.basename(a.patch))); return
    if git(a.src, 'rev-parse', 'HEAD').stdout.strip()[:7] != BASE: raise SystemExit('%s is not at %s' % (a.src, BASE))
    r = git(a.src, 'apply', '--check', '--reverse', '--whitespace=nowarn', a.patch, check=False)
    if r.returncode: raise SystemExit('%s does not hold exactly %s: %s' % (a.src, a.patch, r.stderr.strip()))
    log('worktree %s holds %s' % (a.src, os.path.basename(a.patch)))


def step_pre(a):
    for s in ('sources', 'jar', 'compiler'):
        locked('b93src-' + s, 8, bp(s, *(['--source-workers', '1'] if s == 'sources' else [])), cwd=a.src, env=env_for(a.src))


def step_link(a):
    locked('b93src-link', 12, bp('link', '--link-memory-mb', str(a.link_mb)), cwd=a.src, env=env_for(a.src), exclusive=True)


def step_modlink(a):
    e = env_for(a.src); e['JAVA_TOOL_OPTIONS'] = '-Xss32m'
    cmd = [os.path.join(a.src, 'gradlew.bat'), '--no-daemon', '--console=plain',
           '-Dmaven.repo.local=' + os.path.join(a.src, 'build', 'teavm', 'maven'),
           '-Porg.gradle.java.installations.paths=%s,%s' % (JDK17, JDK25),
           '-Pgame263.reconstructedJar=' + os.path.join(a.src, 'build', 'client-26.3-patched.jar'),
           '-Pweb263.linkMemoryMb=%d' % a.link_mb, '-Pweb263.modEngine=true', ':target_teavm_263:generateWasmGC']
    locked('b93src-modlink', 12, cmd, cwd=a.src, env=e, exclusive=True)


def step_prepare(a):
    cmd = [PY, '-I', 'scripts/mod_engine/prepare.py', '--jdk', JDK25,
           '--jar', os.path.join(MCDIR, 'versions', '26.3', '26.3.jar'),
           '--libraries', os.path.join(MENV, 'gamelibs'), '--mixin-libs', os.path.join(MENV, 'mixinlibs'),
           '--fabric-api', os.path.join(MENV, 'fabric-api-0.169.0+26.3.jar'), '--out', 'build/mod-engine']
    locked('b93src-prepare', 10, cmd, cwd=a.src, env=env_for(a.src))


def step_site(a):
    script = ('import subprocess,sys\nrc=subprocess.call(%r)\nrc=rc or subprocess.call(%r)\nsys.exit(rc)\n') % (
        bp('site', '--fast', '--mod-engine', os.path.join(a.src, 'build', 'mod-engine')),
        [PY, 'scripts/make_offline.py', '--web', 'site', '--minecraft-dir', MCDIR, '--formats', 'html', '--zig', ZIG])
    p = os.path.join(a.src, 'build', 'b93src-site.py'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(script)
    locked('b93src-site', 12, [PY, p], cwd=a.src, env=env_for(a.src), exclusive=True)


def step_package(a):
    # SRC3 fix: the release page comes from build.py package (Brotli 11, no relays, make_offline --profile extreme
    # --xz-preset 9 --no-relays). 'site --fast' + default make_offline gave different p-boot/p-jvm/p-ppmd chunks.
    e = env_for(a.src); e['PATH'] = os.pathsep.join([os.path.dirname(ZIG), e['PATH']]); e['ZIG'] = ZIG
    locked('b93src-package', 12, bp('package', '--mod-engine', os.path.join(a.src, 'build', 'mod-engine')),
           cwd=a.src, env=e, exclusive=True)


def step_out(a):
    src = os.path.join(a.src, 'dist', 'minecraft-26.3-offline-sound.html')
    shutil.copyfile(src, a.out)
    h = hashlib.sha256(open(a.out, 'rb').read()).hexdigest()
    log('wrote %s (%d bytes, sha256 %s)' % (a.out, os.path.getsize(a.out), h[:16]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--patch', default=os.path.join(S9, 'patches', 'ENG1-engine.patch'))   # ENG1
    ap.add_argument('--src', default=os.path.join(S9, 'src'))   # ENG1: the staged worktree
    ap.add_argument('--out', default=os.path.join(S9, 'build', 'src-b93-eng1-offline-sound.html'))   # ENG1
    ap.add_argument('--link-mb', type=int, default=8192)
    ap.add_argument('--from', dest='start', choices=STEPS, default='checkout')
    ap.add_argument('--only', choices=STEPS)
    a = ap.parse_args()
    for k in ('patch', 'src', 'out'): setattr(a, k, os.path.abspath(getattr(a, k)))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    steps = [a.only] if a.only else STEPS[STEPS.index(a.start):]
    t0 = time.time()
    for s in steps: log('== ' + s); globals()['step_' + s](a)
    log('done in %.1f min' % ((time.time() - t0) / 60))


if __name__ == '__main__':
    main()
