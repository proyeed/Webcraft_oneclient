"""Print a mixin's injectors compactly from decompiled source: annotation block + handler signature.
Usage: python inj.py fq.Name [...]"""
import sys, os, glob, re
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\decompiled_src'
for name in sys.argv[1:]:
    rel = name.replace('.', os.sep) + '.java'
    hits = glob.glob(os.path.join(D, '*', 'src', rel)) or glob.glob(os.path.join(D, '_embedded', '**', rel), recursive=True)
    print('=====', name)
    if not hits: print('  NOT FOUND'); continue
    src = open(hits[0], encoding='utf-8', errors='replace').read()
    m = re.search(r'@Mixin\(([^)]*)\)', src)
    print('  @Mixin(', m.group(1).strip()[:200] if m else '?', ')')
    # annotation blocks before methods
    for blk in re.finditer(r'((?:\s*@(?:Inject|Redirect|ModifyArg|ModifyArgs|ModifyVariable|ModifyConstant|WrapOperation|WrapWithCondition|ModifyExpressionValue|ModifyReturnValue|WrapMethod|Overwrite|Shadow|Accessor|Invoker)\b(?:\([^@]*?\))?\s*)+)\s*((?:public|private|protected|static|abstract|final|\s)+[^;{=]+\([^)]*\))', src, re.S):
        ann = ' '.join(blk.group(1).split())
        sig = ' '.join(blk.group(2).split())
        print('  ', ann[:600])
        print('     ->', sig[:300])
