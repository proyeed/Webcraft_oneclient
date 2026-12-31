"""Write recipes\\045-b4-asynclogger.json (D-beta70 reapply.py format). Usage: python make_b4_recipes.py
b4-asynclogger-props-bridge: mod code's java.lang.System.setProperty runs in js_bridge (E.sysProps), not in the translator
native that B3's b3-asynclogger-props hooks (the B4 m4c diagnosis: the mod's bootstrap runs to the end, but no
setProperty call reached that native). Same settings code as B3's recipe, on the bridge's setProperty, same global queue."""
import json, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b3 = [x for x in json.load(open(os.path.join(H, 'recipes', '030-b3-hooks.json'), encoding='utf-8')) if x['id'] == 'b3-asynclogger-props'][0]
rep = b3['replacement']
head = 'c[e]=null==t?"null":b(t);'
tail = 'if(e==="webcraft.rsls.sources"'
assert rep.startswith(head) and rep.endswith(tail)
body = rep[len(head):-len(tail)].replace('var v=c[e],L=', 'var L=', 1)
assert 'c[e]' not in body
anchor = 't.setProperty=function(e,t){var e=Zm(e),r=E.sysProps[e]||null;return E.sysProps[e]=Zm(t),r}'
replacement = ('t.setProperty=function(e,t){var e=Zm(e),r=E.sysProps[e]||null;E.sysProps[e]=Zm(t);'
               '(function(e,v){' + body + '})(e,E.sysProps[e]);return r}')
rec = [dict(id='b4-asynclogger-props-bridge', target='jvm:js_bridge.js', anchor=anchor, replacement=replacement,
            note='Async Logger (B4): System.setProperty from mod code goes through js_bridge (E.sysProps); B3\'s '
                 'b3-asynclogger-props on the translator native never ran. Same asynclogger.webcraft.* / log4j2 async '
                 'keys, same global queue object (globalThis.__webcraftAsyncLog) that b3-asynclogger-queue reads.')]
json.dump(rec, open(os.path.join(H, 'recipes', '045-b4-asynclogger.json'), 'w', encoding='utf-8'), indent=1)
print('wrote 045-b4-asynclogger.json', len(replacement))
