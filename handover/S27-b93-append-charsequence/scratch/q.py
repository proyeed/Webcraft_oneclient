a=open('scratch/t580/jvm_js_translator.js',encoding='utf-8',newline='').read(); b=open('src/built/jvm_js_translator.js',encoding='utf-8',newline='').read()
d=[i for i in range(len(a)) if a[i]!=b[i]]; print(len(d), a[d[0]-12:d[-1]+3], '->', b[d[0]-12:d[-1]+3])
