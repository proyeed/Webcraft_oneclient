"""javap a Webcraft 26.3 class (the port/ version when Webcraft replaces it), optionally filtered.
Usage: python jp.py <a.b.C or a/b/C> [regex filter] [-c]   (-c adds bytecode)"""
import sys, os, re, subprocess
E = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
name = sys.argv[1].replace('.', '/').removesuffix('/class')
flt = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-c' else None
code = '-c' in sys.argv
for base in ('port/' + name, name):
    p = os.path.join(E, base.replace('/', os.sep) + '.class')
    if os.path.exists('\\\\?\\' + p):
        print('###', base)
        out = subprocess.run(['javap', '-p', '-s'] + (['-c'] if code else []) + ['\\\\?\\' + p], capture_output=True, text=True, errors='replace').stdout
        lines = out.splitlines()
        if flt and not code:
            for i, l in enumerate(lines):
                if re.search(flt, l):
                    print(l)
                    if i + 1 < len(lines) and 'descriptor' in lines[i + 1]:
                        print(lines[i + 1])
        elif flt and code:
            # print only methods whose header matches
            on = False
            for l in lines:
                if l.startswith('  ') and not l.startswith('   ') and ('(' in l or l.strip().startswith('static {')):
                    on = bool(re.search(flt, l))
                if on:
                    print(l)
        else:
            print(out)
        break
else:
    print('NOT FOUND', name)
