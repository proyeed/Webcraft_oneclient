"""S24: pull the 'Lucene 10.5.0: original NIOFSDirectory file-channel path' source port out of the base dump (read only)."""
import json, base64, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scratch')
t = open(os.path.join(D, 'src', 'base', 'jvm_js_translator.js'), encoding='utf-8', errors='replace').read()
i = t.find('NIOFSDirectory file-channel'); j = t.rfind('{"', 0, i)
while True:
    try:
        e, n = json.JSONDecoder().raw_decode(t[j:])
        if j + n > i: break
    except Exception:
        pass
    j = t.rfind('{"', 0, j)
print({k: (v if len(str(v)) < 300 else len(str(v))) for k, v in e.items()})
for k, v in e.items():
    if isinstance(v, str) and len(v) > 1000:
        open(os.path.join(D, 'port_' + k + '.class'), 'wb').write(base64.b64decode(v))
print('context before:', t[j - 400:j])
