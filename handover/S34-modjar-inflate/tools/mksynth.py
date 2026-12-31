# Synthetic mod jars that DO have blockstates (the 140 real jars have none), so the equality test can
# tell a wrong skip from a right one.  usage: python mksynth.py <outdir>
import io
import os
import sys
import zipfile

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
D, S = zipfile.ZIP_DEFLATED, zipfile.ZIP_STORED


def jar(files, method=D):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", method) as z:
        for name, data in files:
            if isinstance(data, tuple):  # (bytes, method)
                z.writestr(zipfile.ZipInfo(name), data[0], compress_type=data[1])
            else:
                z.writestr(name, data, compress_type=method)
    return b.getvalue()


def fmj(mid):
    return ('{"schemaVersion":1,"id":"%s","version":"1.0","name":"%s","environment":"*",'
            '"entrypoints":{"main":["x.%s.Main"]},"depends":{"minecraft":"*"}}' % (mid, mid, mid))


VARIANTS = '{"variants":{"facing=north,lit=true":{"model":"a"},"facing=south,lit=false":{"model":"b"}}}'
MULTI = '{"multipart":[{"when":{"north":true},"apply":{"model":"c"}},{"when":{"OR":[{"age":"1|2"},{"age":3}]},"apply":{"model":"d"}}]}'
CLS = b"\xca\xfe\xba\xbe" + b"\0" * 64

free = jar([("fabric.mod.json", fmj("free")), ("x/free/A.class", CLS), ("assets/free/lang/en_us.json", "{}")])
bs = jar([("fabric.mod.json", fmj("innerbs")), ("x/b/B.class", CLS), ("assets/innerbs/blockstates/b.json", VARIANTS)])
deep = jar([("fabric.mod.json", fmj("deep")), ("assets/deep/blockstates/c.json", MULTI)])
holdsdeep = jar([("fabric.mod.json", fmj("holdsdeep")), ("META-INF/jars/deep.jar", deep)])
oddpath = jar([("fabric.mod.json", fmj("odd")), ("assets/odd/models/blockstates/y.json", VARIANTS)])
storedbs = jar([("fabric.mod.json", fmj("storedbs")), ("assets/storedbs/blockstates/s.json", VARIANTS)], S)

jars = {
    "s1-mixed.jar": [
        ("fabric.mod.json", fmj("s1")), ("x/s1/Main.class", CLS),
        ("assets/s1/blockstates/a.json", MULTI),
        ("META-INF/jars/inner-free.jar", free),
        ("META-INF/jars/inner-bs.jar", bs),
        ("META-INF/jars/inner-holdsdeep.jar", holdsdeep),
        ("META-INF/jars/inner-odd.jar", oddpath),
        ("META-INF/jars/inner-stored.jar", (storedbs, S)),
        ("META-INF/jarjar/inner-free2.jar", free),
    ],
    "s2-rootprefix.jar": [
        ("Root/fabric.mod.json", fmj("s2")), ("Root/x/s2/Main.class", CLS),
        ("Root/META-INF/jars/inner-free.jar", free), ("Root/META-INF/jars/inner-bs.jar", bs),
    ],
    # past MAX_NESTED_JARS (128): 130 blockstate-free jars, then two with blockstates
    "s3-cap.jar": [("fabric.mod.json", fmj("s3"))]
        + [("META-INF/jars/f%03d.jar" % i, free) for i in range(130)]
        + [("META-INF/jars/z-bs.jar", bs), ("META-INF/jars/z-holdsdeep.jar", holdsdeep)],
    # the nested jars counted INSIDE skipped jars still move the 128 cap: 61 + 61 + 7 = 129, so z-bs is past it
    "s5-count.jar": [("fabric.mod.json", fmj("s5")),
                     ("META-INF/jars/a1.jar", jar([("fabric.mod.json", fmj("a1"))] + [("META-INF/jars/c%02d.jar" % i, free) for i in range(60)])),
                     ("META-INF/jars/a2.jar", jar([("fabric.mod.json", fmj("a2"))] + [("META-INF/jars/c%02d.jar" % i, free) for i in range(60)]))]
        + [("META-INF/jars/t%d.jar" % i, free) for i in range(7)]
        + [("META-INF/jars/z-bs.jar", bs)],
    # same shape under the cap: a1 + 3 free jars, then blockstates that must be read
    "s6-count-under.jar": [("fabric.mod.json", fmj("s6")),
                           ("META-INF/jars/a1.jar", jar([("fabric.mod.json", fmj("a1"))] + [("META-INF/jars/c%02d.jar" % i, free) for i in range(60)])),
                           ("META-INF/jars/b-holdsdeep.jar", holdsdeep)]
        + [("META-INF/jars/t%d.jar" % i, free) for i in range(3)]
        + [("META-INF/jars/z-bs.jar", bs)],
    "s4-notzip-nested.jar": [("fabric.mod.json", fmj("s4")), ("META-INF/jars/broken.jar", b"not a zip at all"),
                             ("META-INF/jars/inner-bs.jar", bs)],
}
for name, files in jars.items():
    open(os.path.join(out, name), "wb").write(jar(files))
    print("wrote", name)
