import sys, re
src = open(sys.argv[1], encoding='utf-8').read()
def rep(a, b, n=1):
    global src
    assert src.count(a) == n, (a[:60], src.count(a)); src = src.replace(a, b)
rep('"""M1 browser driver', '"""S13 profile driver = CHK-b90-4/tools/p4-run.py (M1/P90-4 driver) plus 3 steps:\n  waitline:<text>[:secs]  wait until a Console line containing <text> arrives (after this step started)\n  profstart:<interval_us>  CDP Profiler.enable + setSamplingInterval + start\n  profstop:<name>          CDP Profiler.stop, writes logs/TAG-<name>.cpuprofile (open in DevTools > Performance, or tools/prof_top.py)\nM1 browser driver')
rep("state = {'screens': []", "TRIG = {}  # waitline text -> time seen\nstate = {'screens': []")
rep("    t = msg.text\n", "    t = msg.text\n    for k in TRIG:\n        if TRIG[k] is None and k in t: TRIG[k] = time.time()\n")
rep("            elif kind == 'reload':", """            elif kind == 'waitline':
                text, _, secs = arg.rpartition(':')
                if not text or not secs.isdigit(): text, secs = arg, '600'
                TRIG[text] = None; end = time.time() + int(secs)
                while time.time() < end and TRIG[text] is None: page.wait_for_timeout(250)
                out('WAITLINE', repr(text), 'seen' if TRIG[text] else 'NOT SEEN', 'after %.1fs' % (time.time() - state['loadT']))
            elif kind == 'profstart':
                _cdp.send('Profiler.enable'); _cdp.send('Profiler.setSamplingInterval', {'interval': int(arg or 1000)})
                _cdp.send('Profiler.start'); out('PROFILER started, interval', arg or 1000, 'us, at %.1fs after open' % (time.time() - state['loadT']))
            elif kind == 'profstop':
                r = _cdp.send('Profiler.stop'); p = LOGS / ('%s-%s.cpuprofile' % (TAG, arg or 'p'))
                p.write_text(json.dumps(r['profile']), encoding='utf-8')
                out('PROFILER stopped at %.1fs after open ->' % (time.time() - state['loadT']), p, '%d nodes %d samples' % (len(r['profile']['nodes']), len(r['profile'].get('samples', []))))
            elif kind == 'reload':""")
open(sys.argv[2], 'w', encoding='utf-8', newline='\n').write(src)
print('wrote', sys.argv[2])
