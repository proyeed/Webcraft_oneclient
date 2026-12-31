"""S35: the Mixin weave-cache tag ("weave" mode of reapply.py).

The translator's woven-class cache (IndexedDB minecraft_web263_mxcache, records <tag>-v15 / <tag>-v16) is keyed on
  tag + side + engine table/classes/mixins digests + rt (part NAMES "embedded:...", not their text, + webcraft version)
  + every jar name:size:sha256 (+ per class: the mixin list Mixin applied to that target).
On the embedded page the tag is the only part of the key that changes when the translator, the bridge or the ports
change. So the tag must cover everything a build can change that can change woven bytes:

  1. the stock page's p-jvm translator and bridge text (before recipes) and its engine chunk hashes + version
     (B93-15's "jvm" mode left these out: a rebuilt stock with the same version and recipes kept the old tag),
  2. the port block (source ports + gpu relocations),
  3. every jvm:* recipe, in build order, EXCEPT ones listed in weave-neutral.json whose full text still hashes to the
     listed sha256 AND that pass the weave-machinery token guard (guard.py),
  4. every non-jvm recipe on the engine/mod hand-off code: js_all:runtime.js, js_all:js_boot_main.js, boot:6.
Everything else (other boot slots, inline scripts, other js_all members: UI, logging, networking, Modrinth, updater)
cannot reach the weave and stays out, as in B93-15. When unsure, a recipe is in the key: unknown = weave input."""
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guard import hits

SCHEMA = 'S35-weave-1'
WEAVE_NONJVM = ('js_all:runtime.js', 'js_all:js_boot_main.js', 'boot:6')
ENGINE_CHUNKS = ('p-jvm', 'p-engine', 'p-engine-table', 'p-engine-classes', 'p-engine-mixins', 'p-engine-fabric',
                 'p-engine-intermediary', 'p-engine-wasm', 'p-wasm')


def rhash(r):
    return hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()


def load_neutral(path):
    if not path: return {}
    return {e['id']: e for e in json.load(open(path, encoding='utf-8'))['recipes']}


def classify(r, neutral):
    """-> (in_key: bool, why: str)"""
    t = str(r.get('target', ''))
    if t.startswith('jvm:'):
        e = neutral.get(r.get('id'))
        if not e: return True, 'jvm'
        if e.get('sha256') != rhash(r): return True, 'jvm (listed neutral but text changed: sha256 mismatch)'
        h = hits(r)
        if h: return True, 'jvm (listed neutral but guard tokens %s)' % h[:4]
        return False, 'neutral:' + e.get('class', '?')
    if t in WEAVE_NONJVM: return True, 'engine-handoff ' + t
    return False, 'non-jvm ' + t.split(':')[0]


def stock_fingerprint(html):
    """html: wc.Html of the STOCK page (before recipes)."""
    jvm = html.jvm_members() if 'p-jvm' in html.spans else {}
    ota = html.ota_hashes() if html.meta('webcraft-ota-hashes') else {}
    return {'version': html.meta('webcraft-version'),
            'translator': hashlib.sha256(jvm.get('js_translator', b'')).hexdigest(),
            'bridge': hashlib.sha256(jvm.get('js_bridge', b'')).hexdigest(),
            'chunks': {k: ota.get(k) for k in ENGINE_CHUNKS}}


def weave_tag(stock_fp, block, recipes, neutral):
    keyed, report = [], []
    for r in recipes:
        k, why = classify(r, neutral)
        report.append((r.get('id'), r.get('target'), k, why))
        if k: keyed.append(r)
    blob = json.dumps({'schema': SCHEMA, 'stock': stock_fp, 'ports': hashlib.sha256(block.encode()).hexdigest(),
                       'recipes': keyed}, sort_keys=True)
    return 'wc-' + hashlib.sha256(blob.encode()).hexdigest()[:10], report
