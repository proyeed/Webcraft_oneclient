"""INJ1 harness only: copy of a modcp zip whose mixins.polyplus.json has no "plugin" (its plugin needs a running
Fabric Loader and would drop PolyPlus's mixins offline), so PolyPlus's MixinOnlineServerEntry takes part.
usage: noplugin.py IN.zip OUT.zip"""
import zipfile, json, sys
src = zipfile.ZipFile(sys.argv[1])
with zipfile.ZipFile(sys.argv[2], 'w') as z:
    for n in src.namelist():
        b = src.read(n)
        if n == 'mixins.polyplus.json':
            import re; b2 = re.sub(rb'\s*\"plugin\"\s*:\s*\"[^\"]*\"\s*,', b'', b); print('dropped plugin', b2 != b); b = b2
        z.writestr(n, b)
