H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-7'
pats = [
    '(function(S){try{var g=globalThis,ls=g.localStorage,doc=g.document;if(!ls||!doc)return;',
    'engineRecoverFromFailure:function(e,t,a){',
    'q.addMethod(K,"classBytes","(Ljava/lang/String;)[B",function(e){var t,a=xe.get(e);return void 0===a&&(a=(t=Se(e))?je(t):null,xe.set(e,a)),a})',
]
for k in ('x7', 'x7L'):
    s = open(H + '\\' + k + r'\jvm\js_translator.js', encoding='utf-8', errors='replace').read()
    for p in pats:
        print(k, s.count(p), p[:60])
