import zipfile, sys
with zipfile.ZipFile(sys.argv[1], 'w') as z:
    z.writestr(zipfile.ZipInfo('assets/'), b'')
    z.writestr(zipfile.ZipInfo('assets/m/'), b'')
    z.writestr('assets/m/a.txt', b'hello world', compress_type=zipfile.ZIP_DEFLATED)
    z.writestr('assets/m/stored.bin', bytes([1,2,3,4]), compress_type=zipfile.ZIP_STORED)
