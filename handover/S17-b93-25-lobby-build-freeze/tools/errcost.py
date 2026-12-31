"""S17: run tools/errcost.html (a) headless without any DevTools client (--dump-dom) and (b) through Playwright (CDP, Runtime enabled,
as every test run here). Prints both results. Own --user-data-dir under S17, deleted after."""
import subprocess, shutil, sys
from pathlib import Path
S = Path(__file__).resolve().parent.parent; html = (S / 'tools' / 'errcost.html').as_uri()
chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
prof = S / 'prof-errcost'
shutil.rmtree(prof, ignore_errors=True)
r = subprocess.run([chrome, '--headless=new', '--user-data-dir=' + str(prof), '--virtual-time-budget=60000', '--dump-dom', html], capture_output=True, text=True, timeout=180)
txt = r.stdout; i = txt.find('<pre id="o">'); print('(a) no DevTools client:\n' + txt[i + 12:txt.find('</pre>', i)])
shutil.rmtree(prof, ignore_errors=True)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch_persistent_context(str(prof), executable_path=chrome, headless=True)
    pg = b.new_page(); pg.goto(html); pg.wait_for_function('document.title==="done"', timeout=180000)
    print('(b) Playwright / CDP attached:\n' + pg.inner_text('#o')); b.close()
shutil.rmtree(prof, ignore_errors=True)
