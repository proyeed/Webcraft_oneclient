"""S33 recipe 633: memo for the translator's java.lang.String.replace(char,char) intrinsic.

Old (one closure per call site, made by the "replace(CC)Ljava/lang/String;" factory in the string intrinsic table):
    a = String.fromCharCode(a); return t.indexOf(a) < 0 ? t : t.split(a).join(String.fromCharCode(n))
That is a pure function of the string value t and the two UTF-16 code units ToUint16(a), ToUint16(n). In the S21
profile it is 511 ms self in the 26.1 s mixin/ASM setup task (436 ms from one compiled caller that does
Class.getName().replace), about 260-440 ns per call in a Node micro-benchmark on dotted class names.

New: one Map per realm (globalThis.__s33rm, shared by every call site of the intrinsic) from t (only primitive
strings of length <= 256) to {k, v}, where k = (a & 65535) << 16 | (n & 65535) is exactly the pair of code units
fromCharCode uses (a & 65535 == ToUint16(a) for every Number). On a hit with the same k it returns v, the value old
code returned for that same (t, a, n). On a miss: when t has no a, t is returned (as old, nothing stored); else a
primitive string uses t.replaceAll(a, b) instead of t.split(a).join(b). With a one-code-unit search string both
replace every non-overlapping occurrence left to right, and a one-char replacement has no $-pattern (a lone "$" is
literal in GetSubstitution), so the value is the same; a non-string receiver keeps split/join. Changed results of
strings up to 256 chars are stored. The Map is cleared when it reaches 32,768 entries (bounded memory; clearing
only causes misses). JS strings have no identity, so a stored value is indistinguishable from a freshly built equal
one (Java == on strings compiles to === on values in both versions).

Writes S33\\recipes\\633-S33-string-replace-cc-memo.json; asserts the anchor x1 in both b93-32 translator dumps."""
import json, os, sys
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
S = os.path.join(H, 'S33-mixin-setup')
A = ('"replace(CC)Ljava/lang/String;":function(e){return function(e,t,a,n){a=String.fromCharCode(a);'
     'return t.indexOf(a)<0?t:t.split(a).join(String.fromCharCode(n))}}')
LOG = ('globalThis.__s33rc||(globalThis.__s33rc=1,console.info("[S33] String.replace(char,char): results are '
       'remembered per string and char pair (strings up to 256 chars, 32768 entries per page or worker)"))')
CAP = 32768
R = ('"replace(CC)Ljava/lang/String;":function(e){let S33m=(' + LOG + ',globalThis.__s33rm||(globalThis.__s33rm=new Map));'
     'return function(e,t,a,n){'
     'var S33k=(65535&a)<<16|65535&n,S33s="string"==typeof t&&t.length<=256,S33c=S33s?S33m.get(t):void 0;'
     'if(void 0!==S33c&&S33c.k===S33k)return S33c.v;a=String.fromCharCode(a);if(t.indexOf(a)<0)return t;'
     'var S33v="string"==typeof t?t.replaceAll(a,String.fromCharCode(n)):t.split(a).join(String.fromCharCode(n));'
     'return S33s&&(' + str(CAP) + '<=S33m.size&&S33m.clear(),S33m.set(t,{k:S33k,v:S33v})),S33v}}')
if __name__ == '__main__':
    for d in ('b32L', 'b32P'):
        tr = open(os.path.join(H, 'B32-b93-32-build', 'src', d, 'jvm_js_translator.js'), encoding='utf-8').read()
        assert tr.count(A) == 1, (d, tr.count(A))
        assert tr.count('S33m') == 0 and tr.count('S33k') == 0 and tr.count('__s33r') == 0
    rec = [dict(id='S33-633-string-replace-cc-memo', target='jvm:js_translator.js', anchor=A, replacement=R)]
    os.makedirs(os.path.join(S, 'recipes'), exist_ok=True)
    json.dump(rec, open(os.path.join(S, 'recipes', '633-S33-string-replace-cc-memo.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
    print('ok anchor x1 in b32L and b32P;', rec[0]['id'])
