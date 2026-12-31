"""WGP1: put the real sha256 of the two b93-37-wgp1 pages and the full name of JJ's log into HANDOVER.md."""
import hashlib, glob, os
W = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\WGP1-webgpu-security-fallback'
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest().upper()
L = sha(os.path.join(W, 'build', 'webcraft-v31-preview-b93-37-wgp1-lithium.html'))
P = sha(os.path.join(W, 'build', 'webcraft-v31-preview-b93-37-wgp1.html'))
J = glob.glob(r'C:\Users\JJ\.kiro\crew\uploads\*webcraft-console-webcraft-v31-preview-b93-36s-lithium-20261228-1436-now.log')[0]
p = os.path.join(W, 'HANDOVER.md'); t = open(p, encoding='utf-8').read()
t = t.replace('SHA_L', '`%s`' % L).replace('SHA_P', '`%s`' % P).replace('JJLOG', '`%s`' % J)
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('filled', L[:12], P[:12], os.path.basename(J)[:12])
