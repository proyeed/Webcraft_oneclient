"""Every org.w3c.dom / javax.xml / org.xml member referenced by classes of all 140 jars (+nested), with users."""
import zipfile, io, os, struct, collections
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
PRE = ('org/w3c/dom/', 'javax/xml/', 'org/xml/sax/')
refs = collections.defaultdict(set)
def cp(b, user):
    n = struct.unpack('>H', b[8:10])[0]; p = 10; utf = {}; cls = {}; nat = {}; mr = []; i = 1
    while i < n:
        t = b[p]
        if t == 1:
            l = struct.unpack('>H', b[p+1:p+3])[0]; utf[i] = b[p+3:p+3+l].decode('utf-8', 'replace'); p += 3 + l
        elif t in (3, 4): p += 5
        elif t in (5, 6): p += 9; i += 1
        elif t == 7: cls[i] = struct.unpack('>H', b[p+1:p+3])[0]; p += 3
        elif t == 8: p += 3
        elif t in (9, 10, 11): mr.append((t,) + struct.unpack('>HH', b[p+1:p+5])); p += 5
        elif t == 12: nat[i] = struct.unpack('>HH', b[p+1:p+5]); p += 5
        elif t == 15: p += 4
        elif t == 16: p += 3
        elif t in (17, 18): p += 5
        elif t in (19, 20): p += 3
        else: return
        i += 1
    for k, c in cls.items():
        nm = utf.get(c, '')
        if nm.startswith(PRE): refs[nm + ' (class)'].add(user)
    for t, c, nt in mr:
        nm = utf.get(cls.get(c), '')
        if nm.startswith(PRE) and nt in nat:
            a, d = nat[nt]; refs['%s.%s%s %s' % (nm, utf.get(a), utf.get(d), {9: 'F', 10: 'M', 11: 'IM'}[t])].add(user)
def scan(z, pre):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))), pre + os.path.basename(n) + '!')
            except Exception: pass
        elif n.endswith('.class'):
            b = z.read(n)
            if any(x.encode() in b for x in PRE):
                try: cp(b, pre + n)
                except Exception: pass
for f in sorted(os.listdir(D)):
    if f.endswith('.jar'): scan(zipfile.ZipFile(os.path.join(D, f)), f + '!')
users = collections.Counter()
for k in sorted(refs):
    us = sorted(refs[k]); print(k, '|', len(us), '|', 'CORE' if any('polycompose-core' in u for u in us) else '-', '|', us[0][:110])
    for u in us: users[u.split('!')[0]] += 1
print('\nby jar:', users.most_common())

