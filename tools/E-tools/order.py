s = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\hook-accessor-ifaces.js', encoding='utf-8').read()
for k in ['let __bn=0', 'bridged="+__bn', 'for(const t of __ts)__one(t)', 'duck interfaces on', 'KeyMapping legacy',
          'registerNativeClass&&', 'TextureTarget",GF', 'accessor interfaces added']:
    print(k, s.find(k))
