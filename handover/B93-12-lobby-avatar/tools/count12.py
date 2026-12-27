import json
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
r260 = json.load(open(H + r'\B93-10-lobby-render\recipes\260-B93-10-bundle-awt-standins.json'))[0]
add260 = r260['replacement'][:len(r260['replacement']) - len(r260['anchor'])]
for k in ('x12', 'x12L'):
    s = open(H + r'\B93-12-lobby-avatar\%s\jvm\js_translator.js' % k, encoding='utf-8', errors='replace').read()
    print(k, '260 code x%d' % s.count(add260), '| 260 anchor x%d' % s.count(r260['anchor']),
          '| xml add x%d' % s.count('var F="webcraft-xml-dom.jar"'), '| standins add x%d' % s.count('var F="webcraft-awt-standins.jar"'))
