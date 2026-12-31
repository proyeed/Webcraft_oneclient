p='target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js'
s=open(p,encoding='utf-8',newline='').read()
a=s.index('// Async Logger (B3): System.setProperty of asynclogger.webcraft.*')
e=s.index('if(key==="webcraft.rsls.sources"&&globalThis.WebcraftOpenAL)',a)
assert s[a:e].rstrip().endswith(':lines(val);}}'), s[e-60:e]
s=s[:a]+s[e:]; open(p,'w',encoding='utf-8',newline='').write(s); print('removed', e-a, 'chars')
