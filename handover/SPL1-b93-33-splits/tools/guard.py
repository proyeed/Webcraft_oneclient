"""S35: weave-machinery token guard. A jvm:* recipe whose anchor, regex or replacement contains any of these tokens
is always weave-relevant, whatever the neutral list says. False positives only keep a recipe in the key (safe side).
usage (survey): guard.py lithium -> prints, per recipe file, how many jvm entries pass/fail the guard."""
import re, json, sys, os

TOKENS = [
    # Mixin / ASM / class bytes
    'spongepowered', 'Mixin', 'mixin', 'objectweb', 'ClassNode', 'ClassReader', 'ClassWriter', 'transform', 'Transform',
    'getResourceBytes', 'defineClass', '_resolveClass', 'resolveClass', 'parseClass', 'accessWidener', 'refmap',
    'webcraftSourcePort', '@@PORT_BLOCK@@', 'remap', 'Remap', 'intermediary', 'Intermediary', 'mappings',
    # cache and engine handoff
    'mxcache', '@@CACHE_TAG@@', 'engineBegin', '__minecraftEngineParts', 'runtimeStamp', 'incKey', 'jarHashes',
    '_modLoader', 'fabric.mod.json', 'modLoader', 'planEngineMods',
    # interpreter / code generation / class model
    'compileMethod', 'new Function', '_stepLim', 'steps', 'invokestatic', 'invokeVirtual', 'invokeInterface', 'invokeSpecial',
    'invokeStatic', 'opcode', 'bytecode', 'constant pool', '.cp', 'vtable', 'itable', '_cacheEpoch', 'clinit', '<init>',
    'interp', 'Interp', 'getStatic', 'putStatic', 'getField', 'putField', 'checkcast', 'instanceof',
    # natives used by ASM/Mixin/plugins while weaving
    'java/lang/String', 'java/lang/StringBuilder', 'java/lang/CharSequence', 'java/util/', 'java/lang/reflect',
    'java/lang/Class', 'java/lang/ClassLoader', 'java/io/', 'java/nio/', 'java/util/zip', 'java/util/jar',
    'java/lang/invoke', 'java/lang/Thread', 'java/lang/System', 'java/lang/Throwable', 'StackTrace',
    'Lcom/google/gson', 'com/google/gson', 'com/google/common', 'Ljava/', 'FileChannel', 'ZipEntry', 'zip', 'vfs', 'VFS',
]


def text(r):
    return '\n'.join(str(r.get(k) or '') for k in ('anchor', 'regex', 'replacement')) + '\n' + json.dumps(r.get('binds') or {})


def hits(r):
    t = text(r)
    return [k for k in TOKENS if k in t]


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(__file__))
    from inputs import load
    import collections
    per = collections.OrderedDict()
    for d, fn, r in load(sys.argv[1] if len(sys.argv) > 1 else 'lithium')['recipes']:
        if not str(r.get('target', '')).startswith('jvm:'): continue
        k = d.split('handover\\')[-1] + '\\' + fn
        h = hits(r); per.setdefault(k, []).append((r['id'], h))
    for k, v in per.items():
        clean = [i for i, h in v if not h]
        print('%-75s jvm %2d guard-clean %2d %s' % (k[:75], len(v), len(clean), ' '.join(clean)[:200]))
