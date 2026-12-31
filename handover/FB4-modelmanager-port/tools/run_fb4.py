"""FB4: run FB1's harness (Webcraft's own WebMixin, FB1 logging copy) on ModelManager, client side, with FB1's
config list and trimmed-config overlay, once per variant. base = no FB4 class; others read work/over-<v>.zip first.
usage: run_fb4.py base good broken-desc ..."""
import os, subprocess, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(D, '..', 'FB1-mojang-fallbacks')
T = os.path.join(D, 'tools'); HD = os.path.join(D, 'work', 'h'); os.makedirs(HD, exist_ok=True)
LIB = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries'
CP = ';'.join([os.path.join(T, 'cls'), os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar'),
               LIB + r'\org\apache\logging\log4j\log4j-api\2.25.2\log4j-api-2.25.2.jar',
               LIB + r'\org\slf4j\slf4j-api\2.0.17\slf4j-api-2.0.17.jar',
               LIB + r'\net\fabricmc\fabric-loader\0.19.5\fabric-loader-0.19.5.jar'])
NP = os.path.join(F, 'work', 'modcp-noplugin.zip')
for v in sys.argv[1:]:
    outp = os.path.join(HD, 'ModelManager-client-' + v)
    props = ['-Dfb1.overlay=' + os.path.join(F, 'work', 'h', 'ModelManager-client.overlay'), '-Dfb1.changed=' + os.path.join(F, 'work', 'changed.txt'), '-Dinj1.all=true']
    if v != 'base': props.append('-Dfb4.over=' + os.path.join(D, 'work', 'over-%s.zip' % v))
    r = subprocess.run(['java'] + props + ['-cp', CP, 'Harness', 'client', 'net.minecraft.client.resources.model.ModelManager', NP, outp,
                        os.path.join(F, 'work', 'h', 'ModelManager-client.cfg')], capture_output=True, text=True, encoding='utf-8', errors='replace')
    open(outp + '.txt', 'w', encoding='utf-8').write(r.stdout + '\n--- stderr ---\n' + r.stderr)
    print('==', v, 'exit', r.returncode)
    for l in r.stdout.splitlines():
        if l.startswith(('[FB1', '    [FB1', '[FAILED]', '[log 1]', '[log 2]')) or ('Critical' in l) or l.startswith('[result]'):
            print('  ', l[:600])
    if r.returncode: print(r.stderr[-1500:])
