"""Apply the four group source patches together (A, B, C, D) on a fresh worktree at b6238a8 with --3way,
report conflicts, and write the combined diff to u1/source-patches/ALL.patch when there are none."""
import subprocess, os, shutil
SRC = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src'
WT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-wt-all'
SP = r'C:\Users\JJ\.kiro\crew\workspace\sp'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'u1', 'source-patches')


def git(*a, cwd=None):
    r = subprocess.run(['git'] + list(a), cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, (r.stdout + r.stderr).strip()


if os.path.exists(WT): git('-C', SRC, 'worktree', 'remove', '--force', WT)
print(git('-C', SRC, 'worktree', 'add', '--detach', WT, 'b6238a8')[0])
os.makedirs(SP, exist_ok=True)
for g in 'ABCD': shutil.copyfile(os.path.join(OUT, g + '.patch'), os.path.join(SP, g + '.patch'))
for g in 'ABCD':
    rc, out = git('apply', '--3way', '--whitespace=nowarn', os.path.join(SP, g + '.patch'), cwd=WT)
    print(g, 'rc', rc); print('\n'.join(out.splitlines()[-8:]))
rc, st = git('status', '--short', cwd=WT); print(st)
rc, conf = git('diff', '--name-only', '--diff-filter=U', cwd=WT); print('conflicted:', conf or 'none')
