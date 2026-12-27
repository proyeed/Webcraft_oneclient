import json, glob, os, sys, re, base64
N = sys.argv[1]
keys = ['IMPL_LOOKUP','memberValues','AnnotationInvocationHandler','AccessibleObject','override','java/awt/Toolkit','Clipboard','DataFlavor','StringSelection','java/awt/Cursor','java/awt/Component','java/awt/event/KeyEvent','STBTruetype','STBTTFontinfo','java/awt/Font','TextAttribute','FontRenderContext','textDilate','KeptMeshes','fancymenu','FancyMenu','SDLMouse','Freelook','freelook','jcocoa']
hits = {}
for f in sorted(glob.glob(os.path.join(N, 'p1', 'ports', '**', '*.json'), recursive=True)):
    try: d = json.load(open(f, encoding='utf-8'))
    except Exception as e: continue
    ents = d if isinstance(d, list) else d.get('entries', d.get('ports', [d]))
    for e in ents:
        if not isinstance(e, dict): continue
        txt = json.dumps({k: v for k, v in e.items() if k not in ('bytes', 'port', 'b64', 'data', 'ported', 'original')})
        blob = ''
        for k in ('bytes', 'port', 'b64', 'data', 'ported', 'original'):
            v = e.get(k)
            if isinstance(v, str):
                try: blob += base64.b64decode(v).decode('latin1')
                except Exception: pass
        for k in keys:
            if k in txt or k in blob:
                hits.setdefault(k, []).append((os.path.relpath(f, N), (e.get('name') or e.get('class') or e.get('original') or e.get('desc') or '')[:100]))
for f in sorted(glob.glob(os.path.join(N, 'p1', 'recipes', '*.json'))):
    for r in json.load(open(f, encoding='utf-8')):
        for k in keys:
            if k in r.get('replacement', ''): hits.setdefault(k, []).append(('recipe ' + os.path.basename(f), r['id']))
for k, v in hits.items():
    print('##', k, len(v))
    for x in v[:12]: print('   ', x)

