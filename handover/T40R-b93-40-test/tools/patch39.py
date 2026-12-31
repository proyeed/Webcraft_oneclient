"""T39 test-side harness edits on p4-run.py (each anchor must match once):
1. memline logs an [FPS2win] window-state line (CDP Browser.getWindowBounds + visibility/focus), so every stay/soak/idle
   memory line carries the OS window state (FPS2 section 5).
2. soak: a OneConfig screen ('Screen' / OneConfig*) that opens in-world is closed with Escape and the soak goes on,
   so the 5-minute stay completes (brief check 7). A disconnect-type screen still stops it."""
from pathlib import Path
p = Path(__file__).with_name('p4-run.py'); s = p.read_text(encoding='utf-8-sig')


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)


rep("def memline(page, label=''):\n    pm = page_mem(page)\n",
    "def winstate(page):\n"
    "    # T39: [FPS2win] window state line (FPS2 section 5 point 1)\n"
    "    try:\n"
    "        c = state.get('_wcdp')\n"
    "        if c is None or state.get('_wpage') is not page:\n"
    "            c = page.context.new_cdp_session(page); state['_wcdp'] = c; state['_wpage'] = page; state['_wid'] = c.send('Browser.getWindowForTarget')['windowId']\n"
    "        ws = c.send('Browser.getWindowBounds', {'windowId': state['_wid']})['bounds'].get('windowState')\n"
    "    except Exception as e: ws = 'ERR ' + str(e)[:60]; state['_wcdp'] = None\n"
    "    try: pv = page.evaluate('[document.visibilityState, document.hasFocus()]')\n"
    "    except Exception as e: pv = ['ERR ' + str(e)[:60], '?']\n"
    "    clog('[FPS2win]', 'step=mem windowState=%s visibility=%s hasFocus=%s' % (ws, pv[0], pv[1]))\n\n\n"
    "def memline(page, label=''):\n    pm = page_mem(page); winstate(page)\n")
rep("        if state['last'] in BAD_SCREENS or state['last'] == 'Screen':\n            out('SOAK-STOP screen', state['last']); shot(page, 'soak-stop'); return False\n",
    "        if state['last'] == 'Screen' or 'OneConfig' in str(state['last']):\n"
    "            # T39: close a OneConfig screen that opened in-world and keep soaking (brief check 7)\n"
    "            state['soak_closed'] = state.get('soak_closed', 0) + 1; out('SOAK closed screen #%d' % state['soak_closed'], state['last']); shot(page, 'soak-close-%d' % state['soak_closed'])\n"
    "            for _ in ('w', 'a', 's', 'd', ' '):\n"
    "                try: page.keyboard.up(_)\n"
    "                except Exception: pass\n"
    "            page.keyboard.press('Escape'); page.wait_for_timeout(2500); out('after Escape screen', state['last']); continue\n"
    "        if state['last'] in BAD_SCREENS:\n            out('SOAK-STOP screen', state['last']); shot(page, 'soak-stop'); return False\n")
p.write_text(s, encoding='utf-8'); print('patched')
