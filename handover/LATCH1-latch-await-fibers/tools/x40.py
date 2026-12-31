"""LATCH1 v3: read the tested b93-40 pages (read only), write their translators, and the same translators with
811 v2's replacement swapped for v3's (each asserted once). usage: x40.py OUTDIR"""
import sys, json, hashlib
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
out = sys.argv[1]; L = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LATCH1-latch-await-fibers'
v2 = json.load(open(L + r'\logs\811-v2-as-in-b93-40.json', encoding='utf-8'))[0]
v3 = json.load(open(L + r'\recipes\811-LATCH1-countdownlatch-waits-on-fibers.json', encoding='utf-8'))[0]
for tag, page in (('b40L', r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html'), ('b40P', r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html')):
    raw = open(page, 'rb').read(); print(tag, page, 'sha256', hashlib.sha256(raw).hexdigest().upper()); del raw
    t = Html(page).jvm_members()['js_translator']; t = t.decode('utf-8') if isinstance(t, bytes) else t
    print('  v2 replacement x%d, v3 replacement x%d' % (t.count(v2['replacement']), t.count(v3['replacement'])))
    assert t.count(v2['replacement']) == 1
    open(out + '\\' + tag + '-translator.js', 'w', encoding='utf-8').write(t)
    open(out + '\\' + tag + '-v3-translator.js', 'w', encoding='utf-8').write(t.replace(v2['replacement'], v3['replacement']))
