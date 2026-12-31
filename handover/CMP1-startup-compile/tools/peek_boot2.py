d = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile\src\b32L\all_js_boot_main', 'r', encoding='utf-8').read()
print(d[57150:63200])
i = d.find('function _t('); print('---_t def', i, d[i:i+800])
