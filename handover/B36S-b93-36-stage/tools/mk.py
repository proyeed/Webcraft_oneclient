from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
src = (H / 'INT1-b93-35-stage' / 'tools' / 'split-int1.py').read_text(encoding='utf-8')
reps = [
 ("# INT1 copy of B34S split.py:", "# B36S copy of INT1 split-int1.py: adds B36S\\inputs\\r790 (BLK2 recipe 790, byte copy) after r780; output B36S\\build as b93-36s, tag B93-36S.\n# INT1 copy of B34S split.py:"),
 ("+ [H / 'INT1-b93-35-stage' / 'inputs' / 'r780']", "+ [H / 'INT1-b93-35-stage' / 'inputs' / 'r780'] + [H / 'B36S-b93-36-stage' / 'inputs' / 'r790']"),
 ("out = str(H / 'INT1-b93-35-stage' / 'build' / ", "out = str(H / 'B36S-b93-36-stage' / 'build' / "),
 ("{'b34': '35s'}", "{'b34': '36s'}"),
 ("'B93-35S' if split", "'B93-36S' if split"),
]
for a, b in reps:
    assert src.count(a) == 1, a
    src = src.replace(a, b)
(H / 'B36S-b93-36-stage' / 'tools' / 'split-b36.py').write_text(src, encoding='utf-8')
