P = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\tools\\kiro-D-run.py'
s = open(P, encoding='utf-8').read()
anchor = "            elif kind == 'saves':"
add = """            elif kind == 'wstack':
                # wstack: pause every dedicated worker through CDP (non-flat Target sessions) and print each one's JS call stack
                try:
                    import json as _j
                    cdp = page.context.new_cdp_session(page); subs = {}; replies = {}
                    def _att(ev): subs[ev['sessionId']] = ev['targetInfo']
                    def _msg(ev):
                        m = _j.loads(ev['message']); replies.setdefault(ev['sessionId'], []).append(m)
                    cdp.on('Target.attachedToTarget', _att); cdp.on('Target.receivedMessageFromTarget', _msg)
                    cdp.send('Target.setAutoAttach', {'autoAttach': True, 'waitForDebuggerOnStart': False, 'flatten': False})
                    time.sleep(2)
                    def _send(sid, mid, method, params=None):
                        cdp.send('Target.sendMessageToTarget', {'sessionId': sid, 'message': _j.dumps({'id': mid, 'method': method, 'params': params or {}})})
                    print('WSTACK workers', len(subs), flush=True)
                    for sid, ti in list(subs.items()):
                        _send(sid, 1, 'Debugger.enable'); _send(sid, 2, 'Debugger.pause')
                        end = time.time() + 15; ev = None
                        while time.time() < end and not ev:
                            time.sleep(0.2)
                            for m in replies.get(sid, []):
                                if m.get('method') == 'Debugger.paused': ev = m['params']; break
                        print('WSTACK worker', ti.get('type'), ti.get('url', '')[-50:], 'paused' if ev else 'not paused in 15 s (idle)', flush=True)
                        if ev:
                            for f in ev['callFrames'][:45]:
                                loc = f['location']; print('WSTACK  ', f.get('functionName') or '?', f.get('url', '')[-30:], loc['lineNumber'], loc.get('columnNumber'), flush=True)
                        _send(sid, 3, 'Debugger.resume'); _send(sid, 4, 'Debugger.disable')
                    cdp.detach()
                except Exception as e: print('WSTACK failed', str(e)[:300], flush=True)
"""
if "kind == 'wstack'" not in s: s = s.replace(anchor, add + anchor, 1)
open(P, 'w', encoding='utf-8').write(s); print('ok', "kind == 'wstack'" in s)
