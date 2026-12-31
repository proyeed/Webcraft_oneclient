"""WGP1: write recipes\\800-WGP1-webgpu-security-fallback.json (2 entries).
 1. jvm:js_translator.js  compile(): a table method that is not callable by mods (bits&1 == 0) but implements an
    abstract method of a Mojang/JDK superclass or interface that IS callable gets that abstract entry, which the engine
    runs as INVOKEINTERFACE/INVOKEVIRTUAL (EngineWeaver.call: abstract -> virtual). Java semantics: Mojang's own
    Window.createWindow calls GpuBackend.createWindow on the backend object, and that is what now runs.
    Everything else in the guard is unchanged: direct calls to a Webcraft-only method, private/static methods, and
    methods with no callable abstract declaration above them in a non-Webcraft class still throw 'is not for mods'.
 2. inline:webcraft-auth-vault-v1: src\\wgp1-flag.js before BLK2's block (790): the tab's WebGPU-failed mark is tied
    to the page build that wrote it."""
import json, os
W = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\WGP1-webgpu-security-fallback'
A1 = 'if(0==(1&a))return 0!=(l.accessFlags&Yo)||"<clinit>"===l.name?null:en(i.name+"."+l.name);'
UP = ('((w1c,w1k)=>{let w1q=[],w1s=new Set,w1a=w1x=>{let w1r=G[w1x];0<=w1r[1]&&w1q.push(W[w1r[1]]);'
      'for(let w1j=0;w1j<w1r[4].length;w1j++)w1q.push(W[w1r[4][w1j]])};w1a(w1c);'
      'for(;w1q.length&&w1s.size<64;){let w1n=w1q.shift();if(w1s.has(w1n)||!K.has(w1n))continue;w1s.add(w1n);'
      'let w1x=K.get(w1n);w1a(w1x);'
      'if(/^(net\\/minecraft\\/client\\/web\\/|com\\/mojang\\/blaze3d\\/webgpu\\/|org\\/lwjgl\\/)/.test(w1n))continue;'
      'let w1i=q(w1x).get(Z(w1n,w1k));if(void 0===w1i)continue;let w1m=p(w1i);'
      'if(0!=(1&w1m.bits)&&0!=(w1m.access&Yo)&&0==(w1m.access&To)){let w1f=ee(w1i);if(null!==w1f)return{f:w1f,via:w1n}}}'
      'return null})(i._eng,e)')
R1 = ('if(0==(1&a)){if(0!=(l.accessFlags&Yo)||"<clinit>"===l.name)return null;'
      '/* WGP1 (recipe 800): Mojang bytecode run here because a mod changed it (Window.createWindow) calls an interface '
      'method (GpuBackend.createWindow) on an object of a port class whose own row mods may not call (WebGpuBackend). '
      'Like Java, that call runs through the callable abstract entry, which the engine dispatches to the object. '
      'Direct calls to port-only methods stay refused. */'
      'let w1u=0==(l.accessFlags&(2|To))?' + UP + ':null;'
      'if(null!==w1u){let w1g=globalThis.__wgp1Up||(globalThis.__wgp1Up=new Set),w1t=i.name+"."+e;'
      'w1g.has(w1t)||(w1g.add(w1t),console.info("[WGP1] "+w1t+" runs through "+w1u.via+"\'s callable abstract entry (engine dispatch to the object), not refused as a port-only method"));'
      'return t(w1u.f)}'
      'return en(i.name+"."+l.name)}')
FLAG = open(os.path.join(W, 'src', 'wgp1-flag.js'), encoding='utf-8').read()
A2 = '/* BLK2 black-screen message (recipe 790).'
recs = [dict(id='WGP1-800-interface-dispatch', target='jvm:js_translator.js', anchor=A1, replacement=R1, count=1),
        dict(id='WGP1-800-webgpu-mark-per-build', target='inline:webcraft-auth-vault-v1', anchor=A2, replacement=FLAG + A2, count=1)]
os.makedirs(os.path.join(W, 'recipes'), exist_ok=True)
p = os.path.join(W, 'recipes', '800-WGP1-webgpu-security-fallback.json')
json.dump(recs, open(p, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
print('wrote', p)
