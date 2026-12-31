import json
d=json.load(open('\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\recipes\\030-accessor-ifaces.json',encoding='utf-8'))
r=d[0]['replacement']; i=r.find('Mixin duck interfaces on early-defined'); print(r[i-300:i+200])
