import json, sys
src = open(r'..\B93-3\chk\x3L\jvm\js_translator.js', encoding='utf-8').read()
old = json.load(open(r'recipes\01-097-E-early-ctor-weave.b88.json', encoding='utf-8'))
rec = old[0] if isinstance(old, list) else old
anchor = '(D=ts(ee,{configs:te,side:re,say:ie,mixinCache:F.mixinCache})).arm()'
i = src.index(anchor); assert src.count(anchor) == 1
end = src.index('})(D,ee,sn)', i) + len('})(D,ee,sn)')
rep = src[i:end]
assert rep.startswith(anchor + ',((V,q,parse)=>{'), rep[:200]
# same block as E10's beta.88 form, renamed the way reapply's fuzzy match renamed it on beta.93
fz = rec['replacement'].replace('(B=Vl(ee,{configs:te,side:re,say:ie,mixinCache:R.mixinCache})).arm()', anchor)
assert fz[:-len('})(B,ee,sn)')] == rep[:-len('})(D,ee,sn)')], 'block differs from the built one'
new = dict(rec); new['id'] = 'E-early-ctor-weave'; new['anchor'] = anchor; new['replacement'] = rep
new['note'] = 'L2: E10 recipe 097 (beta.88 form, sha256 40FC239B...) in its beta.93 form: identical block, with the anchor names reapply fuzzy-renamed on beta.93 (B->D, Vl->ts, R->F) written out, so it applies exact.'
json.dump([new], open(r'recipes\01-097-E-early-ctor-weave.b93.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ok', len(rep))
