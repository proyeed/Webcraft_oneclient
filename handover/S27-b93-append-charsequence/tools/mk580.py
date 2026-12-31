"""S27 recipe 580: Java CharSequence arguments are read as Java specifies, for every CharSequence (defined/mod classes such as
Lucene's CharsRef, anonymous classes, java.lang.reflect.Proxy objects, and native ones).

Old b93-30 behaviour: the bridge's StringBuilder/StringBuffer, String.contentEquals/contains/join, Pattern/Matcher, StringJoiner,
Character.codePoint*(CharSequence,...), Collectors.joining() and the CharSequence interface itself turned a CharSequence
argument into text with a JS-side conversion (Zm / asJsString / the JS toString of the object), which for a defined object
gives "pkg.Class@hash" or "[object Object]", or with toString() where Java reads length()/charAt().

Which call Java makes (JDK 21 sources) and what 580 does:
  chars  = length() + charAt(i) : AbstractStringBuilder.<init>(CS)/append(CS)/append(CS,int,int)/insert(int,CS)/
           insert(int,CS,int,int), String.contentEquals(CS), CharSequence.isEmpty/chars/codePoints/compare,
           Character.codePointAt/Before/Count/offsetByCodePoints(CS,...), Matcher matching, Collectors.joining()
           (StringBuilder::append), Guava Utf8.encodedLength(CS)
  toString() (String.valueOf): String.join, String.contains, StringJoiner(<init>/add/setEmptyValue), Matcher.replaceAll/
           replaceFirst when nothing matches, and subSequence(a,b).toString() for Matcher.group(..) and Pattern.split/
           splitAsStream pieces.
For a String, a String object, or any native (Webcraft-implemented) CharSequence the old fast path is kept: native
CharSequences have toString() == their chars. Only defined classes, proxies and lambda objects take the new calls.
Writes S27\\recipes\\580-S27-charsequence-spec.json; every anchor asserted x1 against S27\\src\\base (b93-30) and against
b93-30 + S26 recipe 570."""
import json, os, sys
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S27-b93-append-charsequence'
MUT = os.environ.get('MUT580', '')  # 'tostring' = mutation: the chars helper uses toString() for defined objects (must be caught)
TR, BR = 'jvm:js_translator.js', 'jvm:js_bridge.js'
R = []
def add(i, tgt, a, r):
    R.append(dict(id='S27-580' + i, target=tgt, anchor=a, replacement=r))

# ---- translator: runtime helpers (object literal of the runtime, right before jvmToString) ----
CHARS_DEF = ('if(null==t)return"null";if(!this._s27D(t)){var v="string"==typeof t?t:this.jvmToString(t,"Ljava/lang/Object;");return void 0===s?v:v.slice(s,e)}'
             'void 0===s&&(s=0,e=this._s27Len(t));for(var r="",a=[],i=s;i<e;i++)a.push(65535&this.invokeInterface(t,lc+"CharSequence","charAt","(I)C",[i])),'
             '8192<=a.length&&(r+=String.fromCharCode.apply(null,a),a.length=0);return r+String.fromCharCode.apply(null,a)')
if MUT == 'tostring':
    CHARS_DEF = ('if(null==t)return"null";var v="string"==typeof t?t:this.jvmToString(t,"Ljava/lang/Object;");return void 0===s?v:v.slice(s,e)')
add('a-rt-helpers', TR, 'jvmToString(t,e){if("Z"===e)return ui(t)?"true":"false";',
    '_s27D(t){return null!=t&&"object"==typeof t&&"string"==typeof t.__cls&&t.__cls!==pc&&(!!t.__proxyHandler||!!t.__samMethodMap||this.definedClasses.has(t.__cls))},'
    '_s27Len(t){return 0|this.invokeInterface(t,lc+"CharSequence","length","()I",[])},'
    '_s27Chars(t,s,e){' + CHARS_DEF + '},'
    '_s27Sub(t,s,e){var r=this.invokeInterface(t,lc+"CharSequence","subSequence","(II)Ljava/lang/CharSequence;",[s,e]);return null==r?"null":this.jvmToString(r,"Ljava/lang/Object;")},'
    'jvmToString(t,e){if("Z"===e)return ui(t)?"true":"false";')

# ---- translator: Character.codePoint*(CharSequence,...) and Guava Utf8 (helper Au) read chars ----
add('b-char-cs', TR, 'function Au(e){return"string"==typeof e?e:qu(zu(e,lc+"CharSequence","toString",Kc,xc))}',
    'function Au(e){return"string"==typeof e?e:Zu._s27Chars(e)}')

# ---- translator: java/util/regex (the Java-regex engine that is in force: Te.__jrx, registered last) ----
# I(e) turned the input CharSequence into text with toString(); Java's Matcher reads length()/charAt(). The one I() caller
# that needs toString() (String.replace(CharSequence,CharSequence): target.toString(), replacement.toString()) keeps it.
add('c-rx-input', TR, 'I=e=>{if(null==e)throw l();return"string"==typeof e?e:String(ie.jvmToString(e,o))}',
    'I=e=>{if(null==e)throw l();return"string"==typeof e?e:ie._s27Chars(e)}')
add('d-str-replace-cs', TR, 'var a=S(this),e=I(e),n=I(t);',
    'var a=S(this),e=String(ie.jvmToString(e,"Ljava/lang/Object;")),n=String(ie.jvmToString(t,"Ljava/lang/Object;"));')
# group(..) = text.subSequence(a,b).toString(); replaceAll/replaceFirst with no match = text.toString();
# toMatchResult(): JDK 20+ keeps text.subSequence(minStart,maxEnd).toString() and reads groups relative to minStart.
add('e-rx-group', TR, 'function fe(e,t){var a=e._g[2*t],t=e._g[2*t+1];return-1===a||-1===t?null:w(e).substring(a,t)}',
    'function fe(e,t){var a=e._g[2*t],t=e._g[2*t+1];return-1===a||-1===t?null:null!==e._cs&&ie._s27D(e._cs)?ie._s27Sub(e._cs,a,t):w(e).substring(a,t)}')
add('f-rx-replaceall', TR, 'function _e(e,t){if(ce(e),!he(e))return w(e);',
    'function _e(e,t){if(ce(e),!he(e))return null!==e._cs&&ie._s27D(e._cs)?String(ie.jvmToString(e._cs,"Ljava/lang/Object;")):w(e);')
add('g-rx-replacefirst-fn', TR, 'a.s+w(e).substring(e._lap)):w(e)}function je(e,t,a){if(null==t)throw l();if(ce(e),!he(e))return w(e);',
    'a.s+w(e).substring(e._lap)):null!==e._cs&&ie._s27D(e._cs)?String(ie.jvmToString(e._cs,"Ljava/lang/Object;")):w(e)}function je(e,t,a){if(null==t)throw l();if(ce(e),!he(e))return null!==e._cs&&ie._s27D(e._cs)?String(ie.jvmToString(e._cs,"Ljava/lang/Object;")):w(e);')
add('h-rx-tomatchresult', TR, '_t:0<=e._first?w(e):null',
    '_t:0<=e._first?null!==e._cs&&ie._s27D(e._cs)?(()=>{var g=e._g,a=e._first,b=e._last;for(var k=0;k<g.length;k+=2)0<=g[k]&&(g[k]<a&&(a=g[k]),g[k+1]>b&&(b=g[k+1]));return" ".repeat(a)+ie._s27Sub(e._cs,a,b)})():w(e):null')
# Pattern.split / splitWithDelimiters / splitAsStream pieces = input.subSequence(a,b).toString(), no match = input.toString()
for k, a in [('h5', 'T(Ie(this,I(e),0,!1))'), ('h6', 'T(Ie(this,I(e),0|t,!1))'), ('h7', 'T(Ie(this,I(e),0|t,!0))')]:
    add(k + '-rx-split-call', TR, a, a.replace('!1))', '!1,e))').replace('!0))', '!0,e))'))
YE = ('function Ie(e,t,a,n){return ye(oe(e,t),t,a,n)}function ye(e,t,a,n){let r=0,i=0;for(var l=0<a,s=[];he(e);)if(!l||r<a-1)0===i&&i===e._first&&e._first===e._last||(s.push(t.substring(i,e._first)),i=e._last,n&&s.push(t.substring(e._first,i)),++r);else if(r===a-1){s.push(t.substring(i)),i=e._last,++r;break}if(0===i)return[t];(!l||r<a)&&s.push(t.substring(i));')
YN = ('function Ie(e,t,a,n,c){return ye(oe(e,t),t,a,n,void 0!==c&&ie._s27D(c)?c:null)}function ye(e,t,a,n,c){let P=(e,a)=>null!==c?ie._s27Sub(c,e,void 0===a?t.length:a):t.substring(e,a),r=0,i=0;for(var l=0<a,s=[];he(e);)if(!l||r<a-1)0===i&&i===e._first&&e._first===e._last||(s.push(P(i,e._first)),i=e._last,n&&s.push(P(e._first,i)),++r);else if(r===a-1){s.push(P(i)),i=e._last,++r;break}if(0===i)return[null!==c?String(ie.jvmToString(c,"Ljava/lang/Object;")):t];(!l||r<a)&&s.push(P(i));')
add('i1-rx-split', TR, YE, YN)
add('i2-rx-splitstream-head', TR, 'T(((e,t)=>{var a=[];if(0===t.length)return[""];let n=oe(e,t),r=0,i=0;for(;he(n);){var l=t.substring(r,n._first);',
    'T(((e,t,c)=>{c=ie._s27D(c)?c:null;let P=(e,a)=>null!==c?ie._s27Sub(c,e,a):t.substring(e,a);var a=[];if(0===t.length)return[""];let n=oe(e,t),r=0,i=0;for(;he(n);){var l=P(r,n._first);')
add('i3-rx-splitstream-tail', TR, 'e=t.substring(r);if(0<e.length){for(;0<i;i--)a.push("");a.push(e)}return a})(this,I(e)))',
    'e=P(r,t.length);if(0<e.length){for(;0<i;i--)a.push("");a.push(e)}return a})(this,I(e),e))')
# ---- translator: Integer/Long.parse*(CharSequence,int,int,int) read charAt (JDK 9+) ----
add('i4-parse-cs-range', TR, 'e=Ha(e);if(t<0||a<t||a>e.length)throw $u(lc+"IndexOutOfBoundsException","Range ["',
    'e=Zu._s27Chars(e);if(t<0||a<t||a>e.length)throw $u(lc+"IndexOutOfBoundsException","Range ["')
# ---- translator: StringJoiner uses toString() (JDK: delimiter.toString(), String.valueOf(newElement)) ----
SJ = ('"<init>(Ljava/lang/CharSequence;)V"(e){if(null==e)throw $u(jc,"The delimiter must not be null");this._delim=qu(e),this._prefix="",this._suffix="",this._parts=[],this._emptyVal=null},'
      '"<init>(Ljava/lang/CharSequence;Ljava/lang/CharSequence;Ljava/lang/CharSequence;)V"(e,t,a){if(null==t)throw $u(jc,"The prefix must not be null");if(null==e)throw $u(jc,"The delimiter must not be null");if(null==a)throw $u(jc,"The suffix must not be null");this._delim=qu(e),this._prefix=qu(t),this._suffix=qu(a),this._parts=[],this._emptyVal=null},'
      '"setEmptyValue(Ljava/lang/CharSequence;)Ljava/util/StringJoiner;"(e){if(null==e)throw $u(jc,"The empty value must not be null");return this._emptyVal=qu(e),this},'
      '"add(Ljava/lang/CharSequence;)Ljava/util/StringJoiner;"(e){return this._parts||(this._parts=[]),this._parts.push(null==e?"null":qu(e)),this},')
add('i-stringjoiner', TR, SJ, SJ.replace('qu(e)', 'Zu.jvmToString(e,Oc)').replace('qu(t)', 'Zu.jvmToString(t,Oc)').replace('qu(a)', 'Zu.jvmToString(a,Oc)'))
# ---- translator: Collectors.joining() is StringBuilder::append(CharSequence): chars ----
add('j-collectors-joining', TR,
    't=>{let a="";for(let e=0;e<t.length;e++)a+=De(t[e]);return a})},"joining(Ljava/lang/CharSequence;)Ljava/util/stream/Collector;"',
    't=>{let a="";for(let e=0;e<t.length;e++)a+=Be._s27Chars(t[e]);return a})},"joining(Ljava/lang/CharSequence;)Ljava/util/stream/Collector;"')

# ---- translator: CharBuffer.wrap(CharSequence) is a live charAt view already; its toString() is
#      str.subSequence(offset+position, offset+limit).toString() in Java (StringCharBuffer) ----
add('j2-charbuffer-wrap-src', TR, 'n=J(1,3,new Ou(n),0,"string"==typeof t?t.length:j.invokeInterface(t,A,"length","()I",xc),Iu,!0);',
    'n=J(1,3,new Ou(n),0,"string"==typeof t?t.length:j.invokeInterface(t,A,"length","()I",xc),Iu,!0);"string"!=typeof t&&j._s27D(t)&&n._mem&&(n._mem._s27cs=t);')
add('j3-charbuffer-tostring', TR, '"toString()Ljava/lang/String;"(){return H(this)}',
    '"toString()Ljava/lang/String;"(){var m=this._mem;if(1===this._kind&&m&&void 0!==m._s27cs){var o=this._at>>1;return j._s27Sub(m._s27cs,o+this._pos,o+this._limit)}return H(this)}')

# ---- bridge: StringBuilder / StringBuffer (function U builds both) ----
add('k-sb-head', BR, 'function U(e){var t="L"+e+";",r={};',
    'function U(e){var t="L"+e+";",r={},__s27c=a.chars,__s27p=a.codePoints;function __s27R(e,t,r){e=null==e?"null":e;var n=v._s27D(e)?v._s27Len(e):(e=v._s27Chars(e)).length;t=Xm(t),r=Xm(r);if(t<0||t>r||r>n)throw v.makeException(Ym+"IndexOutOfBoundsException","start "+t+", end "+r+", length "+n);return"string"==typeof e?e.slice(t,r):v._s27Chars(e,t,r)}')
add('l-sb-init', BR, 'r["<init>(Ljava/lang/CharSequence;)V"]=function(e){this._buf=null==e?"":Zm(e)}',
    'r["<init>(Ljava/lang/CharSequence;)V"]=function(e){this._buf=null==e?"":v._s27Chars(e)}')
add('m-sb-append', BR, 'r["append(Ljava/lang/CharSequence;)"+t]=function(e){return this._buf=l(this)+(null==e?"null":Zm(e)),this}',
    'r["append(Ljava/lang/CharSequence;)"+t]=function(e){return this._buf=l(this)+(null==e?"null":v._s27Chars(e)),this}')
add('n-sb-append-range', BR, 'r["append(Ljava/lang/CharSequence;II)"+t]=function(e,t,r){e=null==e?"null":Zm(e);return this._buf=l(this)+e.substring(Xm(t),Xm(r)),this}',
    'r["append(Ljava/lang/CharSequence;II)"+t]=function(e,t,r){return this._buf=l(this)+__s27R(e,t,r),this}')
add('o-sb-insert', BR, 'r["insert(ILjava/lang/CharSequence;)"+t]=r["insert(ILjava/lang/String;)"+t],',
    'r["insert(ILjava/lang/CharSequence;)"+t]=function(e,t){return n(this,e,null==t?"null":v._s27Chars(t))},r["insert(ILjava/lang/CharSequence;II)"+t]=function(e,t,r,i){return n(this,e,__s27R(t,r,i))},')
add('p-sb-subseq-chars', BR, 'r.toString=function(){return l(this)},',
    'r.toString=function(){return l(this)},r.subSequence=r["subSequence(II)Ljava/lang/CharSequence;"]=function(e,t){var a=l(this);e=Xm(e),t=Xm(t);if(e<0||t>a.length||e>t)throw v.makeException(Ym+"StringIndexOutOfBoundsException","start "+e+", end "+t+", length "+a.length);return a.slice(e,t)},'
    'r.chars=r["chars()Ljava/util/stream/IntStream;"]=function(){return __s27c.call(l(this))},r.codePoints=r["codePoints()Ljava/util/stream/IntStream;"]=function(){return __s27p.call(l(this))},')
add('q-sb-compareto', BR, 'r.compareTo=function(e){var t=l(this),e=null!=e?"string"==typeof e._buf?e._buf:Zm(e):"";return t<e?-1:e<t?1:0}',
    'r.compareTo=function(e){var t=l(this),e=null!=e?"string"==typeof e._buf?e._buf:Zm(e):"";for(var a=Math.min(t.length,e.length),i=0;i<a;i++){var c=t.charCodeAt(i)-e.charCodeAt(i);if(0!=c)return c}return t.length-e.length}')
# ---- bridge: String ----
add('r-str-contentequals', BR, 'a.contentEquals=tg(function(e){return null!=e&&Zm(this)===Zm(e)})',
    'a.contentEquals=tg(function(e){return null!=e&&Zm(this)===v._s27Chars(e)})')
add('s-str-contains', BR, 'a.contains=tg(function(e){return 0<=Zm(this).indexOf(Zm(e))})',
    'a.contains=tg(function(e){return 0<=Zm(this).indexOf(ng(v,e))})')
add('t-str-join', BR, 'var e=Zm(e),r=[];function n(e){r.push(null==e?"null":Zm(e))}',
    'var e=ng(v,e),r=[];function n(e){r.push(null==e?"null":ng(v,e))}')
# ---- bridge: CharSequence interface defaults + static compare ----
LOG = 'globalThis.__s27l||(globalThis.__s27l=1,console.info("[S27] CharSequence arguments are read through length()/charAt()/toString() as Java specifies"))'
CS = ('(function(c,q){var C=Ym+"CharSequence",h=function(e,t){return 65535&v.invokeInterface(e,C,"charAt","(I)C",[t])};p(C,{isInterface:!0,methods:{'
      '"isEmpty()Z":function(){return 0===(v._s27D(this)?v._s27Len(this):v._s27Chars(this).length)?1:0},'
      '"chars()Ljava/util/stream/IntStream;":function(){return c.call(v._s27Chars(this))},'
      '"codePoints()Ljava/util/stream/IntStream;":function(){return q.call(v._s27Chars(this))}},'
      'staticMethods:{"compare(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)I":function(e,t){if(null==e||null==t)throw v.makeException(Ym+"NullPointerException",null);if(e===t)return 0;'
      'var A=v._s27D(e),B=v._s27D(t);if(A&&B&&e.__cls===t.__cls&&v.isInstanceOf(e,Ym+"Comparable"))return 0|v.invokeInterface(e,Ym+"Comparable","compareTo","(Ljava/lang/Object;)I",[t]);'
      'var x=A?null:v._s27Chars(e),y=B?null:v._s27Chars(t),m=A?v._s27Len(e):x.length,n=B?v._s27Len(t):y.length,k=Math.min(m,n);'
      'for(var i=0;i<k;i++){var d=(A?h(e,i):x.charCodeAt(i))-(B?h(t,i):y.charCodeAt(i));if(0!=d)return d}return m-n}}}),' + LOG + '})(a.chars,a.codePoints);')
add('u-charsequence-iface', BR, 'U(Ym+"StringBuilder"),U(Ym+"StringBuffer");', 'U(Ym+"StringBuilder"),U(Ym+"StringBuffer");' + CS)

# ---- checks: each anchor x1 in b93-30 and in b93-30 + 570 ----
base = {TR: open(os.path.join(S, 'src', 'base', 'jvm_js_translator.js'), encoding='utf-8', newline='').read(),
        BR: open(os.path.join(S, 'src', 'base', 'jvm_js_bridge.js'), encoding='utf-8', newline='').read()}
r570 = json.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S26-b93-lucene-bg-compiled\recipes\570-S26-bg-leaf-native-class-cha.json', encoding='utf-8'))
w570 = dict(base)
for e in r570:
    assert w570[e['target']].count(e['anchor']) == 1; w570[e['target']] = w570[e['target']].replace(e['anchor'], e['replacement'], 1)
for name, src in [('b93-30', base), ('b93-30+570', w570)]:
    t = dict(src)
    for x in R:
        n = t[x['target']].count(x['anchor']); assert n == 1, (name, x['id'], n)
        assert x['anchor'] != x['replacement'], x['id']
        t[x['target']] = t[x['target']].replace(x['anchor'], x['replacement'], 1)
    assert '__s27' not in src[TR] and '_s27' not in src[BR]
    print(name, 'all anchors x1:', len(R))
    if name == 'b93-30':
        out = os.path.join(S, 'scratch', 't580' + ('-mut-' + MUT if MUT else ''))
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'jvm_js_translator.js'), 'w', encoding='utf-8', newline='').write(t[TR])
        open(os.path.join(out, 'jvm_js_bridge.js'), 'w', encoding='utf-8', newline='').write(t[BR])
if not MUT:
    os.makedirs(os.path.join(S, 'recipes'), exist_ok=True)
    p = os.path.join(S, 'recipes', '580-S27-charsequence-spec.json')
    json.dump(R, open(p, 'w', encoding='utf-8'), indent=1)
    print('wrote', p, os.path.getsize(p), 'bytes')
