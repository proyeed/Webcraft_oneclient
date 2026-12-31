import struct, sys
d = open(sys.argv[1], 'rb').read()
print(len(d))
n = 0
for i in range(1024):
    off = struct.unpack('>I', d[i * 4:i * 4 + 4])[0]
    if off:
        n += 1
        if n <= 3:
            s = (off >> 8) * 4096
            ln, comp = struct.unpack('>IB', d[s:s + 5])
            print(i, off >> 8, off & 255, 'len', ln, 'comp', comp, d[s + 5:s + 15].hex())
print('chunks', n)
