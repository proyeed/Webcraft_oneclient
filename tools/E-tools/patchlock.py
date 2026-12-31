P = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\tools\\locked.py'
s = open(P).read()
old = "        return {p for p in out if p not in me}\n    first = waiters()"
new = ("        return {p for p in out if p not in me and pid_alive(int(p))}\n"
       "    # E_LOCK_FIRST: waiters recorded when this step was first queued (a restarted step keeps its place)\n"
       "    first = set(os.environ['E_LOCK_FIRST'].split(',')) - {''} if 'E_LOCK_FIRST' in os.environ else waiters()")
assert old in s, 'anchor'
s = s.replace(old, new)
open(P, 'w').write(s)
print('patched')
