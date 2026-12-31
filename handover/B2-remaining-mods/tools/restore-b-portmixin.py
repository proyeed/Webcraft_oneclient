"""Restore B's accepted PortMixin.java: B2's copy (taken before the edit was finished) minus the atordinal case."""
from pathlib import Path
b2 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods\ports\PortMixin.java')
b = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B-partial-mods\ports\PortMixin.java')
s = b2.read_text(encoding='utf-8')
start = s.index('                case "atordinal"')
end = s.index('changes++; } } }', start) + len('changes++; } } }')
while s[end] in '\r\n':
    end += 1
r = s[:start] + s[end:]
b.write_text(r, encoding='utf-8', newline='')
cls = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B-partial-mods\ports\PortMixin.class')
print('restored', len(r), 'atordinal' in r, [l.strip()[:30] for l in r.splitlines() if 'case "' in l])
