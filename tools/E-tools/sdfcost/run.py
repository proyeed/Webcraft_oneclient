import subprocess, glob, os, sys
A = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A\standins'
D = os.path.dirname(os.path.abspath(__file__))
cp = ';'.join([A + r'\test\memc', A + r'\classes\lwjgl', A + r'\classes\stubs'])
subprocess.run(['javac', '-J-Xmx256m', '-nowarn', '-cp', cp, '-d', D, os.path.join(D, 'WalksyCost.java')], check=True)
extra = sys.argv[1:]  # e.g. -Xint
for f in sorted(glob.glob(A + r'\test\otf\sfpro*.otf')):
    r = subprocess.run(['java', '-Xmx256m', *extra, '-XX:+UnlockDiagnosticVMOptions', '-XX:-BytecodeVerificationRemote', '-cp', D + ';' + cp, 'WalksyCost', f],
                       capture_output=True, text=True, timeout=900)
    print(os.path.basename(f), r.stdout.strip(), r.stderr.strip()[-500:], flush=True)
