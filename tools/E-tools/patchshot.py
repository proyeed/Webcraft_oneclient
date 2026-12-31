P = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\tools\\kiro-D-run.py'
s = open(P, encoding='utf-8').read()
helper = '''def shot(page, p):
    # Playwright waits for document.fonts; during a world join the page can hold a font load past 20 s (E-fc1 ended there).
    # Fall back to a raw CDP capture so a slow font load does not end the run.
    try:
        page.screenshot(path=str(p), timeout=20000); return True
    except Exception as e:
        print('SHOT-FALLBACK', p, str(e).splitlines()[0][:120], flush=True)
        try:
            import base64
            cdp = page.context.new_cdp_session(page); d = cdp.send('Page.captureScreenshot', {'format': 'png'}); cdp.detach()
            open(p, 'wb').write(base64.b64decode(d['data'])); return True
        except Exception as e2:
            print('SHOT-FAIL', p, str(e2)[:200], flush=True); return False


'''
a = "with sync_playwright() as pw:"
if 'def shot(page, p)' not in s: s = s.replace(a, helper + a, 1)
s = s.replace("page.screenshot(path=str(p), timeout=20000); print('SHOT', p, 'screen'", "shot(page, p); print('SHOT', p, 'screen'")
s = s.replace("page.screenshot(path=str(p), timeout=20000); print('SHOT', p, flush=True)", "shot(page, p); print('SHOT', p, flush=True)")
open(P, 'w', encoding='utf-8').write(s); print('uses', s.count('shot(page, p)'), 'left', s.count('page.screenshot('))
