# scan2.py with one change: an Authorization header counts only when its value is 16+ token characters
# (scan2 also flagged prose such as 'Authorization: Bearer <token>').
import re, subprocess, os
os.chdir(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'SRC1-b93-11-src', 'tree'))
files = subprocess.run(['git', 'diff', '--cached', '--name-only', '-z'], capture_output=True, text=True).stdout.split('\0')
PAT = re.compile(r'(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{20,}|(?<![A-Za-z0-9+/])AKIA[0-9A-Z]{16}(?![A-Za-z0-9+/=])|xox[bpa]-[\w-]{10,}|'
                 r'-----BEGIN [A-Z ]*PRIVATE KEY|AIza[0-9A-Za-z_-]{35}|lotusjayden|260-?4752|Authorization:\s*(?:(?:Bearer|Basic|token)\s+)?[A-Za-z0-9._~+/=-]{16,}|Cookie:\s*\S+|'
                 r'(?i:(password|passwd|secret|api[_-]?key|access[_-]?token|refresh_token|client_secret)\s*[:=]\s*["\'][^"\'\s]{6,}))')
BADNAME = re.compile(r'(^|/)(\.env[^/]*|cookies?|login data|\.netrc|\.git-credentials|\.npmrc)$|\.(pem|key|p12|pfx|html|log)$', re.I)
hits = 0
for f in filter(None, files):
    if BADNAME.search(f): print('BADNAME', f); hits += 1
    if f.endswith('.jar'): continue
    t = open(f, 'rb').read().decode('utf-8', 'ignore')
    for m in PAT.finditer(t): print('HIT', f, m.group(0)[:12] + '...'); hits += 1
print('scanned', len([f for f in files if f]), 'hits', hits)

