"""QP1: generate recipe 450 (loop budget charges a main-thread loop only for its own time, not for background
threads stepped while it runs) and check its anchors on a translator file.
usage: python mk450.py [translator.js [out.js]]"""
import sys, json
from pathlib import Path
Q = Path(__file__).resolve().parent.parent

# 450a: every main-thread call into the background-thread stepper records how long it ran (start, end, running sum).
A_ANCHOR = 'stepBackgroundThreads(e){void 0!==this._timers&&0<this._timers.length&&this._runTimers();'
A_REPL = ('stepBackgroundThreads(e){if(this._bgActiveFiber||this.__qp1In)return this.__qp1Step(e);'
          'var __q0=performance.now();this.__qp1In=1;try{return this.__qp1Step(e)}finally{this.__qp1In=0;'
          'var __q1=performance.now()-__q0;if(__q1>.02){var __h=this.__qp1H||(this.__qp1H=[]);'
          'this.__qp1Cum=(this.__qp1Cum||0)+__q1;__h.push(__q0,__q0+__q1,this.__qp1Cum);'
          '__h.length>49152&&__h.splice(0,24576)}}},'
          '__qp1Step(e){void 0!==this._timers&&0<this._timers.length&&this._runTimers();')

# 450b: helper on kc: background ms stepped since loop start t (history binary search), plus one Console line per method.
B_ANCHOR = 'loopBudgetError(e,t,a,n){var r=t?String(t.cls)'
B_HELPER = ('qp1BgSince(n,t,a,s){var h=n.__qp1H;if(!h||!h.length)return 0;var N=h.length/3,lo=0,hi=N;'
            'for(;lo<hi;){var m=lo+hi>>1;h[3*m+1]>t?hi=m:lo=m+1}if(lo>=N)return 0;'
            'var b=0<lo?h[3*lo-1]:h[2]-(h[1]-h[0]);h[3*lo]<t&&(b+=t-h[3*lo]);var g=n.__qp1Cum-b;'
            'g<0&&(g=0),s<g&&(g=s);'
            'var L=a&&a.poison?100:0<n.loopBudgetMs?n.loopBudgetMs:12e3;'
            'if(a&&!a.__qp1Said&&L<s&&s-g<=L&&(n.__qp1N=(n.__qp1N||0)+1)<=32){a.__qp1Said=1;'
            'console.info("[QP1] loop in "+String(a.cls).replace(/\\//g,".")+"."+a.m+" has run "+Math.round(s)+'
            '" ms on the clock, "+Math.round(s-g)+" ms of it its own code; the "+Math.round(g)+'
            '" ms of background threads stepped while it ran are not charged to its "+L+" ms loop budget")}'
            'return g},')
B_REPL = B_HELPER + B_ANCHOR

# 450c: the budget check in stepTrip compares the loop's own time (wall time minus background stepping).
C_ANCHOR = ('s=kc.nowMs()-t,t=!(!a||!a.poison);if((t?100:(0<n.loopBudgetMs?n.loopBudgetMs:12e3)*(0<e&&s/e>=.25?10:1))<s'
            '||t&&65536<e)throw void 0!==r&&(kc.sd=r),kc.loopBudgetError(n,a,s,e);')
C_REPL = ('s=kc.nowMs()-t;var __qpo=n._bgActiveFiber?s:s-kc.qp1BgSince(n,t,a,s);t=!(!a||!a.poison);'
          'if((t?100:(0<n.loopBudgetMs?n.loopBudgetMs:12e3)*(0<e&&__qpo/e>=.25?10:1))<__qpo'
          '||t&&65536<e)throw void 0!==r&&(kc.sd=r),kc.loopBudgetError(n,a,__qpo,e);')

R = [
    {"id": "QP1-450a-bg-step-time-record", "target": "jvm:js_translator.js", "anchor": A_ANCHOR, "replacement": A_REPL},
    {"id": "QP1-450b-bg-time-since-loop-start", "target": "jvm:js_translator.js", "anchor": B_ANCHOR, "replacement": B_REPL},
    {"id": "QP1-450c-loop-budget-own-time", "target": "jvm:js_translator.js", "anchor": C_ANCHOR, "replacement": C_REPL},
]
out = Q / 'recipes' / '450-QP1-loop-budget-own-time.json'
out.write_text(json.dumps(R, indent=1), encoding='utf-8')
print('wrote', out, out.stat().st_size)
Path(Q / 'tools' / 'qp1-helper.js').write_text('module.exports={' + B_HELPER[:-1] + '};', encoding='utf-8')
if len(sys.argv) > 1:
    t = Path(sys.argv[1]).read_text(encoding='utf-8')
    for r in R:
        c = t.count(r['anchor']); print(r['id'], 'anchor count', c)
        assert c == 1
        t = t.replace(r['anchor'], r['replacement'])
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(t, encoding='utf-8'); print('patched ->', sys.argv[2])
