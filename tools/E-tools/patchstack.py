P = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\tools\\kiro-D-run.py'
s = open(P, encoding='utf-8').read()
anchor = "            elif kind == 'saves':"
add = """            elif kind == 'jsstack':
                # jsstack: pause the page's main thread through CDP and print the JS call stack (to see where a hung page is busy)
                try:
                    cdp = page.context.new_cdp_session(page); got = {}
                    cdp.on('Debugger.paused', lambda ev: got.setdefault('ev', ev))
                    cdp.send('Debugger.enable'); cdp.send('Debugger.pause')
                    end = time.time() + 30
                    while 'ev' not in got and time.time() < end: time.sleep(0.2)
                    ev = got.get('ev')
                    if ev:
                        for f in ev['callFrames'][:60]:
                            loc = f['location']; print('JSSTACK', f.get('functionName') or '?', f.get('url', '')[-40:], loc['lineNumber'], loc.get('columnNumber'), flush=True)
                    else: print('JSSTACK none (no pause within 30 s)', flush=True)
                    cdp.send('Debugger.resume'); cdp.send('Debugger.disable'); cdp.detach()
                except Exception as e: print('JSSTACK failed', str(e)[:200], flush=True)
"""
if "kind == 'jsstack'" not in s: s = s.replace(anchor, add + anchor, 1)
open(P, 'w', encoding='utf-8').write(s); print('ok', "kind == 'jsstack'" in s)
