"""S33: rank the mixin-setup window by kind of Webcraft work (self time). usage: rank.py T0 T1
Uses the pickled S21 profile written by callers.py. Categories are by function key (name @script:line:col)."""
import sys, pickle, collections, re, os
P = pickle.load(open(os.path.join(os.path.dirname(__file__), '..', 'logs', 's21prof1.cpuprofile.s33.pkl'), 'rb'))
OFF = 1.8; T0, T1 = float(sys.argv[1]), float(sys.argv[2])
nodes = {n['id']: n for n in P['nodes']}
def key(n):
    cf = n['callFrame']; return '%s @s%s:%d:%d' % (cf['functionName'] or '(anon)', cf['scriptId'], cf['lineNumber'], cf['columnNumber'])
CATS = [
    ('String.replace(char,char) intrinsic (recipe 633)', r'^\(anon\) @s19:4:48245$'),
    ('class-file decode/parse (ae, cn, k, class pack)', r'^(ae|cn|k) @s19:0:1254|^\(anon\) @s19:0:34431$|^decode @s0'),
    ('inline caches / virtual dispatch (ic*, Pa, Da, Ra, Re, stepFirst)', r'^(ic[A-Z][A-Za-z0-9]*|Pa|Da|Ra|Re|stepFirst) @s19|^\(anon\) @s19:4:4|^Re @s19:607'),
    ('class/method lookup (resolveClassName, _resolveClassNoInit, _lookupMethodHierarchy, _getCompiledOrNativeMethod, _callFound, getClassObj)', r'^(resolveClassName|_resolveClassNoInit|_lookupMethodHierarchy|_getCompiledOrNativeMethod|_callFound|getClassObject|_getClassName|Wt\.getClassObj|_isAssignableFrom|isInstanceOf|_hasStubAncestor) @'),
    ('native HashMap/HashSet tables (Dt, Bt, ins, sadd, tableSet, Nt)', r'^(Dt|Bt|ins|sadd|tableSet|Nt|ia|ha|ca|At|wt) @s19:428'),
    ('String.hashCode (lh)', r'^lh @s19'),
    ('array allocation (_newObjectArray, _newPrimitiveArray, k@2029)', r'^(_newObjectArray|_newPrimitiveArray|k) @s19:428:20'),
    ('method compile to JS (jn and helpers)', r'^(jn|T|u|ih|E|n|jt|j|h) @s19:0:12[56]'),
    ('lambda/invoke wrappers (l@1257x, lambdaBound, newInstance, _invokeMethodHandle)', r'^(l|a|e) @s19:0:1257|^(lambdaBound|_invokeMethodHandle|newInstance)'),
    ('GC', r'^\(garbage collector\)'),
]
C = collections.Counter(); tot = 0; other = collections.Counter()
S, D = P['samples'], P['timeDeltas']; t = P['startTime']
for k in range(len(S)):
    t += D[k]; ts = (t - P['startTime']) / 1e6 + OFF
    if not (T0 <= ts < T1): continue
    d = (D[k + 1] if k + 1 < len(D) else 0) / 1000.0; tot += d
    n = nodes[S[k]]; kk = key(n); sid = int(n['callFrame']['scriptId']); f = n['callFrame']['functionName']
    for name, rx in CATS:
        if re.search(rx, kk): C[name] += d; break
    else:
        if f.startswith('jvm__') or sid > 20: C['compiled mod/Mixin/ASM code (jvm__ scripts)'] += d
        elif sid == 19: C['other translator runtime'] += d; other[kk] += d
        elif sid == 20: C['bridge (s20)'] += d
        else: C['other'] += d
print('window %.1f-%.1f s: %.0f ms' % (T0, T1, tot))
for k, v in C.most_common(): print('%8.0f ms %5.1f%%  %s' % (v, 100 * v / tot, k))
print('-- largest in "other translator runtime"'); [print('%8.0f  %s' % (v, k)) for k, v in other.most_common(12)]
