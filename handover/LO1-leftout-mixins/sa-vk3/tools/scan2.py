import os
e=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\eng90\engine-classes'
for r,_,fs in os.walk(e):
  for f in fs:
    if not f.endswith('.class'): continue
    b=open(os.path.join(r,f),'rb').read()
    if b'com/mojang/blaze3d/pipeline/PipelineCache' in b and not f.startswith('PipelineCache'): print(os.path.relpath(os.path.join(r,f),e))
