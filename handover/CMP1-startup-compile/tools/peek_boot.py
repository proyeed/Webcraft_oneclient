import re, sys
d = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile\src\b32L\all_js_boot_main', 'r', encoding='utf-8').read()
for m in re.finditer(r'_t\("[^"]*",\d+\)', d): print(m.start(), m.group())
i = d.find('_t("Compiling",45)')
print(d[i-1200:i+4000])
