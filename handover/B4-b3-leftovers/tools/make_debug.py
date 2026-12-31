"""Temporary diagnostic recipes for B4 (never delivered): trace System.setProperty keys and the asynclogger entrypoints.
Lines start with '[mods] [b4-diag]' and go to console.error so the test driver prints them."""
import json, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = []
a1 = 'c[e]=null==t?"null":b(t);'
R.append(dict(id='b4-debug-setprop', target='jvm:js_translator.js', anchor=a1,
              replacement=a1 + '/log4j|asynclogger/.test(e)&&console.error("[mods] [b4-diag] setProperty "+e+"="+c[e]);'))
a2 = 'try{var u=c(o,a);ee.invokeInterface(u,a,n,"()V",uc),l++,s&&s.ran.push(t+":"+o.spec)}catch(e){$(o.modId,"Entrypoint "+t+":"+o.spec,e)}'
R.append(dict(id='b4-debug-entry', target='jvm:js_translator.js', anchor=a2,
              replacement='"asynclogger"===o.modId&&console.error("[mods] [b4-diag] entrypoint "+t+" "+o.spec);try{var u=c(o,a);ee.invokeInterface(u,a,n,"()V",uc),l++,s&&s.ran.push(t+":"+o.spec);"asynclogger"===o.modId&&console.error("[mods] [b4-diag] entrypoint done "+t)}catch(e){"asynclogger"===o.modId&&console.error("[mods] [b4-diag] entrypoint error "+t+" "+e+" "+(e&&e.detailMessage));$(o.modId,"Entrypoint "+t+":"+o.spec,e)}'))
os.makedirs(os.path.join(H, 'recipes-debug'), exist_ok=True)
for f in os.listdir(os.path.join(H, 'recipes-debug')): os.remove(os.path.join(H, 'recipes-debug', f))
json.dump(R, open(os.path.join(H, 'recipes-debug', 'diag.json'), 'w', encoding='utf-8'), indent=1)
print('ok', len(R))
