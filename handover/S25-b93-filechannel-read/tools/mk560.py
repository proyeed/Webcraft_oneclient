"""S25 recipe 560 (+ diag 596): FileChannel.read(dst,pos)/size() copy only what they return.

Before (b93-29 + 550): FileChannel.read and size() call Ne(this) -> sg.readBytes(path) -> fsOps.read(path), which asks the
engine x_fsRead(path) (a fresh byte[] of the whole file) and then copies ALL of it into a JS Uint8Array in 64 KB chunks
(x_save into the block + set), and read() then hands back only dst.remaining() bytes; size() only takes .length.
After: the same fresh x_fsRead(path) answer is asked on every call (no cache, nothing kept between calls), but only the
asked range [pos, pos+min(remaining, len-pos)) is copied out of it (fsOps.readRange), and size() takes x_arrayLength of it
without copying (fsOps.length). Same engine call, same array, a sub-range of the same copy loop -> same bytes, and
every write by any path is seen exactly as before because nothing is cached.
Read-only channels (_ro: jar/resource entries) and the no-engine fallback (localStorage, g null) keep the old code path.
Writes recipes\\560-S25-filechannel-range.json and diag\\596-S25-diag.json."""
import json, os
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S25-b93-filechannel-read'
src = os.path.join(D, 'scratch', 'src', 'base')
tr = open(os.path.join(src, 'jvm_js_translator.js'), encoding='utf-8').read()
br = open(os.path.join(src, 'jvm_js_bridge.js'), encoding='utf-8').read()

A1 = '},write(e,t,a){return j.x_fsWrite(e,Sa(t),a?1:0)},list(e){'
R1 = ('},readRange(e,t,r){e=j.x_fsRead(e);if(null===e)return null;'
      'var a=j.x_arrayLength(e),n=t<a?Math.min(r,a-t):0,o=new Uint8Array(n);'
      'for(let i=0;i<n;i+=65536){var s=n-i<65536?n-i:65536;be(e,t+i,s),o.set(h().B.subarray(0,s),i)}'
      'return{n:a,b:o}},length(e){e=j.x_fsRead(e);return null===e?0:j.x_arrayLength(e)}' + A1[1:])
A2 = 'readBytes(e){var e=Dr(e);return g?M(e)?null:g.read(e):'
R2 = ('readRange(e,t,r){var n=Dr(e);if(g&&g.readRange)return M(n)?null:g.readRange(n,t,r);var a=this.readBytes(e);'
      'return a?{n:a.length,b:t<a.length?a.subarray(t,t+Math.min(r,a.length-t)):new Uint8Array(0)}:null},'
      'fileLength(e){var n=Dr(e);if(g&&g.length)return M(n)?0:g.length(n);var a=this.readBytes(e);return a?a.length:0},' + A2)
A3 = 'size(){return B(this),ag(E,Ne(this).length)}'
R3 = 'size(){return B(this),ag(E,void 0!==this._ro?this._ro.length:sg.fileLength(this._path))}'
A4 = 'return 0===i?0:t>=(r=Ne(this)).length?-1:(i=Math.min(i,r.length-t),C._buffers.fill(e,r.subarray(t,t+i)),n||(this._pos=t+i),0|i)}'
R4 = ('return 0===i?0:void 0!==this._ro?t>=(r=this._ro).length?-1:(i=Math.min(i,r.length-t),C._buffers.fill(e,r.subarray(t,t+i)),n||(this._pos=t+i),0|i)'
      ':null===(r=sg.readRange(this._path,t,i))||t>=r.n?-1:(i=r.b.length,C._buffers.fill(e,r.b),n||(this._pos=t+i),0|i)}')
for a, s in ((A1, tr), (A2, br), (A3, br), (A4, br)):
    assert s.count(a) == 1, (a[:60], s.count(a))
R = [dict(id='S25-560a-fsops-range', target='jvm:js_translator.js', anchor=A1, replacement=R1),
     dict(id='S25-560b-sg-range', target='jvm:js_bridge.js', anchor=A2, replacement=R2),
     dict(id='S25-560c-channel-size', target='jvm:js_bridge.js', anchor=A3, replacement=R3),
     dict(id='S25-560d-channel-read', target='jvm:js_bridge.js', anchor=A4, replacement=R4)]
json.dump(R, open(os.path.join(D, 'recipes', '560-S25-filechannel-range.json'), 'w', encoding='utf-8'), indent=1)

# ---- diag 596 (measurement only, applied after 560): per-path counts + old-vs-new compare on every call + write check
A5 = 'function Ne(e){return void 0!==e._ro?e._ro:sg.readBytes(e._path)||new Uint8Array(0)}'
DIAG = r'''var __s25={t0:Date.now(),P:new Map,cmp:0,diff:0,sz:0,szdiff:0,first:[],last:0,realm:"undefined"!=typeof window?"page":"worker"};
function __s25p(p){var s=__s25.P.get(p);s||(s={r:0,s:0,ret:0,old:0,f:((Date.now()-__s25.t0)/1e3).toFixed(1),l:0},__s25.P.set(p,s));s.l=((Date.now()-__s25.t0)/1e3).toFixed(1);return s}
function __s25eq(a,b){if(a.length!==b.length)return!1;for(var i=0;i<a.length;i++)if(a[i]!==b[i])return!1;return!0}
function __s25log(force){var n=Date.now();if(!force&&n-__s25.last<30000)return;__s25.last=n;var A=[];__s25.P.forEach(function(v,k){A.push([k,v])});A.sort(function(x,y){return y[1].old-x[1].old});var T={r:0,s:0,ret:0,old:0};A.forEach(function(x){T.r+=x[1].r;T.s+=x[1].s;T.ret+=x[1].ret;T.old+=x[1].old});
console.info("[S25] "+__s25.realm+" t="+((n-__s25.t0)/1e3).toFixed(0)+"s paths "+A.length+" read calls "+T.r+" size calls "+T.s+" bytes returned "+T.ret+" bytes copied by the old path "+T.old+" | compared reads "+__s25.cmp+" differ "+__s25.diff+" | compared sizes "+__s25.sz+" differ "+__s25.szdiff);
for(var i=0;i<Math.min(25,A.length);i++){var v=A[i][1];console.info("[S25] "+__s25.realm+" path "+A[i][0]+" read "+v.r+" size "+v.s+" returned "+v.ret+" old-copied "+v.old+" first "+v.f+"s last "+v.l+"s")}}
function __s25r(p,t,i){var r=sg.readRange(p,t,i),o=sg.readBytes(p)||new Uint8Array(0),s=__s25p(p);s.r++;s.old+=o.length;
var oa=t>=o.length?-1:Math.min(i,o.length-t),na=null===r||t>=r.n?-1:r.b.length;__s25.cmp++;
if(oa!==na||na>0&&!__s25eq(o.subarray(t,t+oa),r.b)){__s25.diff++;__s25.diff<=20&&console.warn("[S25] DIFFER read "+p+" pos "+t+" want "+i+" old "+oa+" new "+na)}na>0&&(s.ret+=na);__s25log(!1);return r}
function __s25l(p){var n=sg.fileLength(p),o=(sg.readBytes(p)||new Uint8Array(0)).length,s=__s25p(p);s.s++;s.old+=o;__s25.sz++;n!==o&&(__s25.szdiff++,__s25.szdiff<=20&&console.warn("[S25] DIFFER size "+p+" old "+o+" new "+n));__s25log(!1);return n}
function __s25chk(){try{var L=[],ok=0,bad=0,P="/config/s25check.bin",Q="/config/s25check2.bin";
function c(tag,p){for(var o=sg.readBytes(p),n=sg.fileLength(p),k=[0,1,7,100,4095,4096,65535,65536,65537,99999,1e6],q=0;q<k.length;q++)for(var w=[1,16,4096,65536,1e6],z=0;z<w.length;z++){var t=k[q],m=w[z],r=sg.readRange(p,t,m),oa=!o||t>=o.length?-1:Math.min(m,o.length-t),na=null===r||t>=r.n?-1:r.b.length;oa===na&&(na<=0||__s25eq(o.subarray(t,t+oa),r.b))?ok++:(bad++,L.push(tag+" pos "+t+" want "+m+" old "+oa+" new "+na))}(o?o.length:0)===n?ok++:(bad++,L.push(tag+" size old "+(o?o.length:0)+" new "+n))}
function B(n,s){for(var a=new Uint8Array(n),i=0;i<n;i++)a[i]=(i*31+s)&255;return a}
c("missing",P);sg.writeBytes(P,B(70000,1),!1);c("bridge write 70000",P);sg.writeBytes(P,B(3000,2),!0);c("bridge append 3000",P);
sg.writeBytes(P,B(70000,3),!1);c("same-size rewrite",P);sg.writeBytes(P,B(10,4),!1);c("shrink to 10 (truncate path)",P);
sg.renameRaw(P,Q);c("after rename (old name)",P);c("after rename (new name)",Q);
sg.deleteEntry(Q);c("after delete",Q);sg.writeBytes(P,new Uint8Array(0),!1);c("empty file",P);sg.deleteEntry(P);c("deleted again",P);
console.info("[S25check] "+__s25.realm+" bridge write/append/rewrite/truncate/rename/delete: ok "+ok+" bad "+bad+(L.length?" | "+L.slice(0,10).join("; "):""))}catch(x){console.warn("[S25check] failed "+x)}}
setTimeout(__s25chk,150000);setInterval(function(){__s25log(!0)},60000);
'''
R5 = DIAG + A5
A6 = R3; R6 = 'size(){return B(this),ag(E,void 0!==this._ro?this._ro.length:__s25l(this._path))}'
A7 = ':null===(r=sg.readRange(this._path,t,i))||t>=r.n?-1:'; R7 = ':null===(r=__s25r(this._path,t,i))||t>=r.n?-1:'
DG = [dict(id='S25-596a-diag-fns', target='jvm:js_bridge.js', anchor=A5, replacement=R5),
      dict(id='S25-596b-diag-size', target='jvm:js_bridge.js', anchor=A6, replacement=R6),
      dict(id='S25-596c-diag-read', target='jvm:js_bridge.js', anchor=A7, replacement=R7)]
json.dump(DG, open(os.path.join(D, 'diag', '596-S25-diag.json'), 'w', encoding='utf-8'), indent=1)
print('ok 560 x4, 596 x3')
