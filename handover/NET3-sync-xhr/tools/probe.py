import sys
s = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B33S-b93-33-stage\src\b33L\jvm_js_translator.js', encoding='utf-8').read()
a = 13253274; st = s.rfind('function C(', 12900000, a); print(st, s[st:st+1400]); print('===')
for k in ['_isPoolWorker:!0,_interruptibleWait:!1,_pendingInterrupt:!1,frames:[t],state:"RUNNABLE",wakeAtMs:0,waitObj:null,waitQueue:null,unparkPermit:!1,_retryInvoke:!1,done:!1}',
          'ga(t,e.threadObj,e._execObj||null,n,e.entryClsName),An(t,e)}',
          'return ha(a,l,s),t}let t=r||void 0===i?null:i,o=null,u=0|a._execDepth;',
          'function An(e,t,a){',
          'if(t.frames.pop(),!(0<t.frames.length))return An(l,t),a;On(t.frames[t.frames.length-1].stack,Ea,Ma)',
          'if(t.frames.pop(),!(0<t.frames.length))return An(l,t),a;On(t.frames[t.frames.length-1].stack,xa,Ta)',
          '_settleFuture(']:
    print(s.count(k), k[:70])
