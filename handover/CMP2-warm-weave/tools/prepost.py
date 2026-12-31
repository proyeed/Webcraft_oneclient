import glob, os, re
out = []
for f in sorted(glob.glob(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave\scratch\plug\*\*.javap.txt')):
    b0 = open(f, 'rb').read(); t = (b0.decode('utf-16') if b0[:2] in (b'\xff\xfe', b'\xfe\xff') else b0.decode('utf-8', 'replace')).replace('\r\n', '\n')
    blocks = re.split(r'\n(?=  \S)', t)
    for b in blocks:
        if re.search(r' (preApply|postApply)\(', b.split('\n')[0]):
            out.append('### ' + os.path.basename(os.path.dirname(f)) + ' :: ' + os.path.basename(f) + '\n' + b)
s = '\n'.join(out); open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave\logs\prepost.txt', 'w', encoding='utf-8').write(s); print(s)
