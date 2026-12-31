from pathlib import Path
T = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\A-tmp')
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A-oneclient-ui\HANDOVER.md')
s = H.read_text(encoding='utf-8')
ports = (T / 'ports-table.md').read_text(encoding='utf-16').replace('\r\n', '\n').split('\n\n')[0].strip()
tests = (T / 'tests.md').read_text(encoding='utf-8').strip()
cw = (T / 'cw.md').read_text(encoding='utf-8').strip()
full = (T / 'fullpack.txt').read_text(encoding='utf-8').strip() if (T / 'fullpack.txt').exists() else 'see Still open'
tests = tests.replace('FULLPACK_RESULT', full)
for k, v in (('PORTS_TABLE', ports), ('TESTS_TABLE', tests), ('CREATE_WORLD', cw)):
    assert k in s, k
    s = s.replace(k, v)
H.write_text(s, encoding='utf-8')
print(H, len(s.encode('utf-8')), 'bytes')
