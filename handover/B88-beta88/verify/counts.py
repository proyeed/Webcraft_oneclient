p='target_teavm_263/wasm-gc/minecraft-web-jvm-translator.js'
s=open(p,encoding='utf-8',newline='').read()
for k in ['function __s2Leaf(','function __s3V(','// S2-060-interp-leaf-def','// S3-100-cha-safe-def','function __s3Run(','_semAcqWait=function','S1-023-remap-scan-indexof','S1-024-loop-budget','S4-140: keep','S4-140: getEntry','S3-bg-fair-least-used-first:','[S3-131]','__s1GetFieldIC','_s1GetFieldIC(fieldName','_s1GetFieldIC(ref,obj)','icHit=','A4-early','[mods] A6: ','[mods] A3: ','B88 recipe 161']:
    print(s.count(k), k)
