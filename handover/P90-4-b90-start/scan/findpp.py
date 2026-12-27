import zipfile
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar')
for n in z.namelist():
    if not n.endswith('.class'): continue
    b=z.read(n)
    for pat in (b'OneConfigUIBridge',b'openLastSession',b'oneconfig/api/ui/v1/OneConfigUI',b'keybindOpen',b'OneConfigKeybind'):
        if pat in b: print(pat.decode(), n)
