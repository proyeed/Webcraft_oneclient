# NET5: which of the recipes added between b93-29 and b93-33s touch CompletableFuture / executors / lambda and interface
# dispatch / class or method caches. Prints id, target, size, keyword hits.
import json, re, glob, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
dirs = [H + r'\B30-b93-30-build\r5*0', H + r'\B31-b93-31-build\r5*0', H + r'\B32-b93-32-build\r600b'] + [H + r'\B34S-b93-34-stage\inputs\r' + r for r in ('620','625','633','645','646','650','700','710','720','721')]
KW = r'CompletableFuture|Executor|invokeInterface|__samMethodMap|__jsCallable|_invokeMethodHandle|__lambda|_invokeLambdaProxy|_vcache|_scache|_lookupMethodHierarchy|isInstanceOf|_resolveClassNoInit|_getOrCreateStub|_stubReturn|__s3Run|__s3Safe|samIface|Supplier|Function|_retryInvoke|_bgActiveFiber|_settleFuture'
def flat(o):
    if isinstance(o, list):
        for x in o: yield from flat(x)
    elif isinstance(o, dict):
        if 'id' in o and ('anchor' in o or 'replacement' in o or 'find' in o): yield o
        else:
            for v in o.values(): yield from flat(v)
for d in dirs:
    for f in sorted(glob.glob(d + r'\*.json')):
        for x in flat(json.load(open(f, encoding='utf-8'))):
            t = json.dumps(x, ensure_ascii=False)
            hits = {}
            for m in re.findall(KW, t): hits[m] = hits.get(m, 0) + 1
            print('%-40s %-24s %6d %s' % (x.get('id'), str(x.get('target'))[:24], len(t), ' '.join('%s:%d' % kv for kv in sorted(hits.items(), key=lambda kv: -kv[1])[:7])))
