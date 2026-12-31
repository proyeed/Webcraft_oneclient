"""Re-apply Kiro's Webcraft fixes to a stock Webcraft offline HTML (beta.69 layout or newer).

usage:
  python reapply.py STOCK.html OUT.html --recipes recipes.json [--recipes more.json ...]
                    --ports DIR [--ports DIR2 ...] [--gpu gpu-relocations.json] [--tag NAME] [--dry-run]

Inputs
  STOCK.html   unmodified Webcraft HTML (p-jvm payload with js_translator/js_bridge, p-ppmd js_all, p-boot slots).
  --ports DIR  folder of port-entry JSON files. Each file holds one entry {original, ported, length, name}
               or a list of them (base64 class bytes; length = len(original bytes)). Duplicates (same original)
               are dropped, first one wins (files are read in sorted name order).
  --recipes    JSON list of hook recipes:
                 {"id": "...", "target": "jvm:js_translator.js" | "js_all:<member>.js" | "boot:<slot>" |
                                      "inline:<marker text>",
                  "anchor": "...", "replacement": "...", "count": 1,          # or "regex": "...", "replacement": "..."
                  "binds": {"Xy": "snippet that contains Xy"}, "optional": false}
               An anchor is first matched exactly. If that fails it is matched again with every short (<=2 char)
               identifier treated as a renamable wildcard (minifier renames between betas); the identifiers it
               binds are renamed in the replacement too. "binds" resolve extra short identifiers used only in the
               replacement. Placeholders in replacements: @@PORT_BLOCK@@ (gpu relocations + port table +
               webcraftSourcePort) and @@CACHE_TAG@@ (hash of ports + recipes, for translator cache keys).
Output
  OUT.html with webcraft-ota-hashes and minecraft-cache-key recomputed. Webcraft-version is left as in STOCK.
"""
import sys, os, re, json, glob, hashlib, argparse, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')  # S35 copy: wc.py lives there
from wc import Html

KEYWORDS = {'if', 'in', 'do', 'of'}
TOK = re.compile(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'|`(?:[^`\\]|\\.)*`|[A-Za-z_$][\w$]*|\d[\w.]*|\s+|.', re.S)
REGEX_PREV = set('(,=:[!&|?{};+-*%<>~^')


def lex(s):
    """Crude JS lexer: strings, template literals, regex literals (heuristic), identifiers, other chars."""
    out = []; i = 0; prev = ''
    while i < len(s):
        # U1: comments are single tokens (D's lexer read '/* ... */' as a regex literal and could swallow code after it)
        if s.startswith('/*', i):
            j = s.find('*/', i + 2); j = len(s) if j < 0 else j + 2
            out.append(('c', s[i:j])); i = j; continue
        if s.startswith('//', i) and (prev == '' or prev in REGEX_PREV or prev == 'x' or True):
            j = s.find('\n', i); j = len(s) if j < 0 else j
            out.append(('c', s[i:j])); i = j; continue
        if s[i] == '/' and (prev == '' or prev in REGEX_PREV) and i + 1 < len(s) and s[i + 1] not in '/*':
            j = i + 1; cls = False
            while j < len(s):
                c = s[j]
                if c == '\\': j += 2; continue
                if c == '[': cls = True
                elif c == ']': cls = False
                elif c == '/' and not cls: break
                elif c == '\n': j = -1; break
                j += 1
            if j > 0 and j < len(s):
                j += 1
                while j < len(s) and s[j].isalpha(): j += 1
                out.append(('re', s[i:j])); i = j; prev = 'x'; continue
        m = TOK.match(s, i); t = m.group(0)
        kind = 'str' if t[0] in '"\'`' else 'id' if re.match(r'[A-Za-z_$]', t) else 'ws' if t.isspace() else 'p'
        out.append((kind, t)); i = m.end()
        if kind != 'ws': prev = t if kind == 'p' else 'x'
    return out


def is_short(kind, t): return kind == 'id' and len(t) <= 2 and t not in KEYWORDS


def fuzzy_regex(anchor):
    parts = []; names = {}
    for kind, t in lex(anchor):
        if is_short(kind, t):
            if t in names: parts.append('(?P=%s)' % names[t])
            else:
                names[t] = 'g%d' % len(names)
                parts.append(r'(?<![\w$])(?P<%s>[A-Za-z_$][\w$]?)(?![\w$])' % names[t])
        else:
            parts.append(re.escape(t))
    return re.compile(''.join(parts)), names


def rename(text, mp, raw=False):
    if not mp: return text
    if raw:  # replacement is a fragment inside a string literal: rename by word boundary
        return re.sub(r'(?<![\w$])(' + '|'.join(re.escape(k) for k in mp) + r')(?![\w$])', lambda m: mp[m.group(1)], text)
    return ''.join(mp.get(t, t) if is_short(k, t) else t for k, t in lex(text))


def resolve_binds(src, binds, mp):
    for ident, snippet in (binds or {}).items():
        if ident in mp: continue
        if snippet in src: mp[ident] = ident; continue
        rx, names = fuzzy_regex(snippet)
        found = {m.group(names[ident]) for m in rx.finditer(src)}
        if len(found) != 1: raise RuntimeError('bind %s: %d distinct matches' % (ident, len(found)))
        mp[ident] = found.pop()


def apply_recipe(src, r, subst):
    rep = r['replacement']
    for k, v in subst.items(): rep = rep.replace(k, v)
    want = r.get('count', 1)
    if 'regex' in r:
        new, n = re.subn(r['regex'], lambda m: m.expand(rep), src)
        if (want != 'any' and n != want) or n == 0: raise RuntimeError('regex matched %d, want %s' % (n, want))
        return new, 'regex x%d' % n
    anchor = r['anchor']
    n = src.count(anchor)
    if n and (want == 'any' or n == want):
        mp = {}; resolve_binds(src, r.get('binds'), mp)
        return src.replace(anchor, rename(rep, {k: v for k, v in mp.items() if k != v}, r.get('raw_rename'))), 'exact x%d renamed %s' % (n, {k: v for k, v in mp.items() if k != v})
    rx, names = fuzzy_regex(anchor)
    ms = list(rx.finditer(src))
    if not ms or (want != 'any' and len(ms) != want):
        raise RuntimeError('anchor matched exact %d / fuzzy %d, want %s' % (n, len(ms), want))
    out = []; pos = 0; how = []
    for m in ms:
        mp = {ident: m.group(g) for ident, g in names.items()}
        resolve_binds(src, r.get('binds'), mp)
        mp = {k: v for k, v in mp.items() if k != v}
        how.append(mp)
        out.append(src[pos:m.start()]); out.append(rename(rep, mp, r.get('raw_rename'))); pos = m.end()
    out.append(src[pos:])
    return ''.join(out), 'fuzzy x%d renamed %s' % (len(ms), how[0])


def load_ports(dirs):
    entries = []; seen = set()
    for d in dirs:
        files = sorted(glob.glob(os.path.join(d, '**', '*.json'), recursive=True))
        for f in files:
            data = json.load(open(f, encoding='utf-8'))
            for e in (data if isinstance(data, list) else [data]):
                if not all(k in e for k in ('original', 'ported', 'length', 'name')):
                    raise RuntimeError('%s: port entry needs original, ported, length, name' % f)
                raw = base64.b64decode(e['original'])
                if len(raw) != int(e['length']): raise RuntimeError('%s: length %s != decoded %d (%s)' % (f, e['length'], len(raw), e['name']))
                base64.b64decode(e['ported'])
                if e['original'] in seen: continue
                seen.add(e['original'])
                entries.append({'original': e['original'], 'ported': e['ported'], 'length': int(e['length']), 'name': str(e['name'])})
    return entries


PORT_FUNCS = ('const webcraftSourcePortsByLength=new Map;for(const entry of webcraftSourcePorts){let bucket=webcraftSourcePortsByLength.get(entry.length);'
              'if(!bucket){bucket=[];webcraftSourcePortsByLength.set(entry.length,bucket)}bucket.push(entry)}'
              'function webcraftSourcePort(bytes){if(!bytes)return bytes;const entries=webcraftSourcePortsByLength.get(bytes.length);if(!entries)return bytes;'
              'for(const entry of entries){if(!entry.originalBytes)entry.originalBytes=Uint8Array.from(atob(entry.original),c=>c.charCodeAt(0));'
              'let same=true;for(let index=0;index<bytes.length;index++){if(bytes[index]!==entry.originalBytes[index]){same=false;break}}if(!same)continue;'
              'if(!entry.portedBytes){entry.portedBytes=Uint8Array.from(atob(entry.ported),c=>c.charCodeAt(0));console.info("[mods] Applied source compatibility port: "+entry.name)}'
              'return entry.portedBytes}return bytes}')


def port_block(entries, gpu):
    return ('const webcraftGpuRelocations=' + json.dumps(gpu, separators=(',', ':')) + ';const webcraftSourcePorts=' +
            json.dumps(entries, separators=(',', ':'), ensure_ascii=True) + ';' + PORT_FUNCS)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('stock'); ap.add_argument('out')
    ap.add_argument('--recipes', action='append', default=[]); ap.add_argument('--ports', action='append', default=[])
    ap.add_argument('--gpu'); ap.add_argument('--tag', default='kiro'); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--dump', help='also write every patched script into this folder')
    a = ap.parse_args()
    recipes = []
    for f in a.recipes: recipes += json.load(open(f, encoding='utf-8'))
    entries = load_ports(a.ports)
    gpu = json.load(open(a.gpu, encoding='utf-8')) if a.gpu else {}
    block = port_block(entries, gpu)
    if os.environ.get('REAPPLY_TAG_MODE') == 'weave':
        # S35: the tag covers only what can change woven class bytes (stock translator/bridge + engine chunks,
        # port block, jvm:* recipes not reviewed neutral, engine hand-off non-jvm recipes). See S35 weavetag.py.
        sys.path.insert(0, os.environ.get('REAPPLY_WEAVETAG_DIR', os.path.dirname(os.path.abspath(__file__))))
        import weavetag
        neutral = weavetag.load_neutral(os.environ.get('REAPPLY_WEAVE_NEUTRAL', ''))
        tag, rep = weavetag.weave_tag(weavetag.stock_fingerprint(Html(a.stock)), block, recipes, neutral)
        print('weave tag: %d of %d recipes keyed, %d neutral-listed left out' % (sum(1 for x in rep if x[2]), len(rep),
              sum(1 for x in rep if x[3].startswith('neutral:'))), flush=True)
    elif os.environ.get('REAPPLY_TAG_MODE') == 'jvm':
        # S14 F1 (B93-15): the translator's Mixin cache tag depends only on what can change woven classes: the
        # port block (ports + gpu relocations) and every jvm:* recipe. Build name and boot/js_all/inline-only
        # recipes are left out, so a preview that changes only those reuses the previous preview's Mixin cache.
        jvm_recipes = [r for r in recipes if str(r.get('target', '')).startswith('jvm:')]
        tag = 'wc-' + hashlib.sha256((block + json.dumps(jvm_recipes, sort_keys=True)).encode()).hexdigest()[:10]
    else:
        tag = a.tag + '-' + hashlib.sha256((block + json.dumps(recipes, sort_keys=True)).encode()).hexdigest()[:10]
    subst = {'@@PORT_BLOCK@@': block, '@@CACHE_TAG@@': tag}
    h = Html(a.stock)
    print('stock', h.meta('webcraft-version'), 'ports', len(entries), 'gpu relocations', len(gpu), 'recipes', len(recipes), 'cache tag', tag, flush=True)
    targets = {}
    jvm = h.jvm_members() if 'p-jvm' in h.spans else None
    jsall = h.js_all_members(); slots = h.boot_slots()

    def get(t):
        if t in targets: return targets[t]
        kind, _, name = t.partition(':')
        if kind == 'jvm':
            if jvm is None or name[:-3] not in jvm: raise RuntimeError('no p-jvm member ' + name)
            v = jvm[name[:-3]]
        elif kind == 'js_all': v = jsall[name[:-3]]
        elif kind == 'boot': v = slots[int(name)]
        elif kind == 'inline':
            idx = [i for i in range(len(h.inline)) if name.encode() in h.inline_body(i)]
            if len(idx) != 1: raise RuntimeError('inline marker %r found in %d scripts' % (name, len(idx)))
            v = h.inline_body(idx[0])
        else: raise RuntimeError('bad target ' + t)
        targets[t] = v.decode('utf-8'); return targets[t]

    failed = 0
    for r in recipes:
        try:
            src = get(r['target'])
            targets[r['target']], how = apply_recipe(src, r, subst)
            print('  ok   %-28s %-22s %s' % (r['id'], r['target'], how[:160]), flush=True)
        except Exception as e:
            if r.get('optional'): print('  skip %-28s %-22s %s' % (r['id'], r['target'], e)); continue
            print('  FAIL %-28s %-22s %s' % (r['id'], r['target'], e)); failed += 1
    if failed: print('FAILED recipes:', failed); sys.exit(1)
    # syntax check every changed script with node --check (skipped when node is missing)
    import tempfile, subprocess, shutil
    node = shutil.which(os.environ.get('NODE', 'node'))
    with tempfile.TemporaryDirectory() as td:
        for t, v in targets.items():
            p = os.path.join(td, re.sub(r'[^\w.-]', '_', t) + '.js'); open(p, 'w', encoding='utf-8').write(v)
            if a.dump: os.makedirs(a.dump, exist_ok=True); shutil.copy(p, os.path.join(a.dump, os.path.basename(p)))
            if node:
                r = subprocess.run([node, '--check', p], capture_output=True, text=True)
                if r.returncode: print('SYNTAX ERROR in', t, r.stderr[-1500:]); sys.exit(1)
        print('syntax check:', 'ok' if node else 'skipped (node not found)', len(targets), 'scripts')
    if a.dry_run: print('dry run: nothing written'); return
    for t, v in targets.items():
        kind, _, name = t.partition(':'); b = v.encode('utf-8')
        if kind == 'jvm': jvm[name[:-3]] = b
        elif kind == 'js_all': jsall[name[:-3]] = b
        elif kind == 'boot': slots[int(name)] = b
        elif kind == 'inline':
            idx = [i for i in range(len(h.inline)) if name.encode() in h.inline_body(i)][0]; h.set_inline(idx, b)
    if jvm is not None and any(t.startswith('jvm:') for t in targets): h.set_jvm_members(jvm)
    if any(t.startswith('js_all:') for t in targets): h.set_js_all_members(jsall)
    if any(t.startswith('boot:') for t in targets): h.set_boot_slots(slots)
    h.refresh_hashes()
    h.write(a.out)
    print('wrote', a.out, os.path.getsize(a.out), 'version', h.meta('webcraft-version'), 'key', h.meta('minecraft-cache-key'))


if __name__ == '__main__':
    main()


