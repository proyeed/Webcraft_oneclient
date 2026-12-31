P = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\tools\\kiro-D-run.py'
s = open(P, encoding='utf-8').read()
old = "errors:(r.errors||[]).length,first:(r.errors||[])[0]}))"
new = "errors:(r.errors||[]).length,first:(r.errors||[])[0],last:(r.errors||[]).slice(-3)}))"
if old in s: s = s.replace(old, new)
anchor = "            elif kind == 'saves':"
add = """            elif kind == 'recdiff':
                # recdiff: print the mods whose error list grew since the last 'records' step, with their newest errors
                recs = page.evaluate('''()=>globalThis.__minecraftEngineSite?.engine?.records?.map(r=>({id:r.id,status:r.runtimeStatus,n:(r.errors||[]).length,last:(r.errors||[]).slice(-3).map(String)}))||[]''')
                base = state.get('recbase', {})
                for r in recs:
                    if r['n'] > base.get(r['id'], 0): print('NEWERR', r['id'], r['status'], r['n'] - base.get(r['id'], 0), json.dumps(r['last'])[:1500], flush=True)
"""
if "kind == 'recdiff'" not in s: s = s.replace(anchor, add + anchor)
old2 = "                if os.environ.get('RECORDS_JSON'): Path(os.environ['RECORDS_JSON']).write_text(json.dumps(recs, indent=0))"
new2 = old2 + "\n                state['recbase'] = {r['id']: r['errors'] for r in recs}"
if "state['recbase'] = {" not in s: s = s.replace(old2, new2)
open(P, 'w', encoding='utf-8').write(s); print('ok', "recbase" in s)
