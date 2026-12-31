import re, glob, os
d = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\build\webcraft-v31-preview-b93-32-lithium.html', 'rb').read()
for m in re.finditer(rb'MC_WASM_B64|simd_kernels', d): print('html', m.start(), d[max(0,m.start()-150):m.start()+150][:300])
for f in glob.glob(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile\src\b32L\*'):
    b = open(f, 'rb').read()
    for m in list(re.finditer(rb'MC_WASM_B64|simd_kernels_0', b))[:3]: print(os.path.basename(f), m.start(), b[max(0,m.start()-200):m.start()+120])
