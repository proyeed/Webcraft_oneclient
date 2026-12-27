import json,base64,os
L=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins'
P=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P6-polydium-superseded'
d=json.load(open(L+r'\ports\50-c6-final\C6-polydium-relocated.final-0416.json'))
for i,n in [(32,'MixinGlBlendEnableIndexed'),(38,'MixinGlRenderPassDirty')]:
  open(P+r'\work\c6-%s.class'%n,'wb').write(base64.b64decode(d[i]['ported'])); print(d[i]['name'])
