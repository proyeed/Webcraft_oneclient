import re, os
N = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(N, 'tools', 'x90', 'jvm', 'js_translator.js'), encoding='utf-8').read()
i = s.find('"createCustomCursor(Ljava/awt/Image;')
ms = [m for m in re.finditer(r'=\((\w+),(\w+)\)=>(\w+)\.registerNativeClass\(\1,\2\)', s) if m.start() < i]
m = ms[-1]; print(m.group(0), 'distance', i - m.start())
j = s.rfind('function ', 0, m.start()); print(s[j:j + 120])
# regNew minified: the function that checks <rt>.nativeClasses.has(name) and then calls regAugment
rt = m.group(3)
for mm in re.finditer(r'(\w+)=function\((\w+),(\w+)\)\{if\(%s\.nativeClasses\.has\(\2\)\)' % re.escape(rt), s[m.start():i]):
    print('regNew =', mm.group(1), mm.group(0))
k = s.find('"stbtt_FreeSDF(Ljava/nio/ByteBuffer;)V"(){}})})}')
print('stb end', k, s[k-0:k+60])
for nm in ('"java/awt/Toolkit",', '"java/awt/Cursor",{', '"org/lwjgl/stb/STBTruetype",{', '"org/lwjgl/stb/STBTTFontinfo",{', '"java/awt/event/KeyEvent",{', '"java/awt/Component",{'):
    p = s.find(nm); print(nm, repr(s[p-12:p+2]), s.count(nm))
