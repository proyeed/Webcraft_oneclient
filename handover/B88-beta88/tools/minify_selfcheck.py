import subprocess, sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from minify import minify
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(B, 'src'); V = os.path.join(B, 'verify'); os.makedirs(V, exist_ok=True)
pairs = [('minecraft-web-jvm-translator.js', 'jvm/js_translator.js'), ('minecraft-web-jvm-bridge.js', 'jvm/js_bridge.js'),
         ('minecraft-web-modrinth.js', 'js_all/js_modrinth.js'), ('minecraft-web-shell.js', 'boot/slot4.bin'), ('minecraft-web-updater.js', 'js_all/js_updater.js')]
for f, x in pairs:
    data = subprocess.run(['git', '-C', src, 'show', 'b88:target_teavm_263/wasm-gc/' + f], capture_output=True).stdout
    p = os.path.join(V, 'stock-' + f); open(p, 'wb').write(data)
    o = minify(p, p + '.min')
    a = open(o, 'rb').read(); b = open(os.path.join(B, 'tools', 'x88', x), 'rb').read()
    print(f, 'identical' if a == b else 'DIFFERENT %d vs %d' % (len(a), len(b)))
