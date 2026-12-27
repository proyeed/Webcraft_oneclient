import re, mmap, hashlib, base64, sys, types
W = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work'
sys.path.insert(0, W + r'\webcraft-cap')
m = types.ModuleType('build_xz_decoder'); m.build = None; sys.modules[m.__name__] = m
import minecraft_xz as x


def chunks(path):
    f = open(path, 'rb'); mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    out = {}
    pos = 0; idx = 0
    for mt in re.finditer(rb'<script([^>]*)>', mm):
        end = mm.find(b'</script>', mt.end()); body = mm[mt.end():end]
        idm = re.search(rb'id="([^"]+)"', mt.group(1))
        cid = idm.group(1).decode() if idm else 'inline%d' % idx
        if not idm: idx += 1
        enc = re.search(rb'data-enc="([^"]+)"', mt.group(1)); enc = enc.group(1).decode() if enc else 'none'
        out[cid] = (enc, body)
    head = mm[:mm.find(b'<script')]
    out['head'] = ('none', head)
    return out


def decode(enc, body):
    if enc == 'uutf4': return x.uutf4_html_decode(body.decode())
    if enc == 'b64': return base64.b64decode(body)
    return body


if __name__ == '__main__':
    a = chunks(sys.argv[1]); b = chunks(sys.argv[2])
    for k in sorted(set(a) | set(b)):
        if k not in a or k not in b: print(k, 'only in', 'b' if k in b else 'a'); continue
        same = a[k][1] == b[k][1]
        print(k, a[k][0], len(a[k][1]), len(b[k][1]), 'same' if same else 'DIFF')
