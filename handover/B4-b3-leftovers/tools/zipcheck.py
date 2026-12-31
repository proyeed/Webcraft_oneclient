"""Check that recipe 047 anchors exist exactly once after B3's 030 recipes are applied to v30a's translator (read-only)."""
import json, os
root = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\b3-v30a'
t = open(os.path.join(root, 'jvm_js_translator.js'), encoding='utf-8').read()
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
for f in [H + r'\B3-last-mods\recipes\030-b3-hooks.json', H + r'\B4-b3-leftovers\recipes\047-b4-zip-engine.json']:
    d = json.load(open(f, encoding='utf-8')); d = d['recipes'] if isinstance(d, dict) else d
    for r in d:
        if r['target'] != 'jvm:js_translator.js': continue
        n = t.count(r['anchor'])
        print(f'{r["id"]:30} anchor x{n}')
        if n == 1: t = t.replace(r['anchor'], r['replacement'])
i = t.find('getName","()Ljava/lang/String;"')
print('scope check, Aa has r and a in view code:', 'r.name)' in t and i > 0)
