// t197.js <recipe json> <test zip>: runs the zip-view factory moved by recipe 197 against a real zip with a mock translator.
const fs = require('fs'), zlib = require('zlib');
const rec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const b = rec.find(r => r.id === 'P90-197b-stubreturn-zipview').replacement;
const PRE = 'globalThis.__webcraftZipView=', i0 = b.indexOf(PRE) + PRE.length, i1 = b.indexOf('))(this,n,sig)},_stubReturn(');
const F = eval('(' + b.slice(i0, i1) + ')');
const zipBytes = fs.readFileSync(process.argv[3]);
const t = {
  makeException: (c, m) => { const e = new Error(c + ': ' + m); e.jcls = c; return e; },
  newInstance: (c, d, a) => c === 'java/io/FileInputStream' ? { path: a[0] } : c === 'java/io/ByteArrayInputStream' ? { bytes: a[0] } : { __cls: c, list: [] },
  invokeVirtual: (o, n, d, a) => n === 'readAllBytes' ? new Uint8Array(zipBytes) : n === 'close' ? undefined : n === 'getPath' ? o.p : n === 'add' ? (o.list.push(a[0]), 1) : (() => { throw new Error('unexpected ' + n); })(),
  invokeStatic: () => null,
  _inflateGzip: g => new Uint8Array(zlib.gunzipSync(Buffer.from(g))),
};
const z = { __e: 1, __wcAs: 'java/util/zip/ZipFile', __wcZipArg: 'test.zip' };
const call = (sig, ...args) => { const f = F(t, z, sig); return f && f.apply(z, args); };
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
ok(F(t, z, 'getName()Ljava/lang/String;') === null, 'other ZipFile methods are not taken by the view');
const G = 'getEntry(Ljava/lang/String;)Ljava/util/zip/ZipEntry;', S = 'getInputStream(Ljava/util/zip/ZipEntry;)Ljava/io/InputStream;';
const e1 = call(G, 'assets/m/a.txt'); ok(e1 && e1._name === 'assets/m/a.txt' && e1.__cls === 'java/util/zip/ZipEntry' && e1._size === 11n, 'getEntry file -> entry (name, size)');
const e2 = call(G, 'assets/m'); ok(e2 && e2._name === 'assets/m/', 'getEntry "dir" -> stored "dir/" entry (JDK fallback)');
const e3 = call(G, 'assets/m/'); ok(e3 && e3._name === 'assets/m/', 'getEntry "dir/" -> entry');
ok(call(G, 'assets/m/nope.txt') === null, 'getEntry missing -> null');
ok(call(G, 'assets/m/a.txt/') === null, 'getEntry "file/" -> null (JDK does not strip the slash)');
let npe = false; try { call(G, null); } catch (e) { npe = e.jcls === 'java/lang/NullPointerException'; } ok(npe, 'getEntry(null) -> NPE');
const s1 = call(S, e1); ok(s1 && Buffer.from(s1.bytes).toString() === 'hello world', 'getInputStream deflated entry -> bytes');
const s2 = call(S, call(G, 'assets/m/stored.bin')); ok(s2 && s2.bytes.length === 4 && s2.bytes[0] === 1, 'getInputStream stored entry -> bytes');
const en = call('entries()Ljava/util/Enumeration;'); const names = []; while (en.hasMoreElements()) { const x = en.nextElement(); ok(x !== null, 'entries element non-null ' + (x && x._name)); names.push(x._name); }
ok(names.join(',') === 'assets/,assets/m/,assets/m/a.txt,assets/m/stored.bin', 'entries order ' + names.join(','));
ok(call('size()I') === 4, 'size 4');
console.log(fails ? 'FAILED ' + fails : 'all ok'); process.exit(fails ? 1 : 0);
