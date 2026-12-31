import zipfile,re
z=zipfile.ZipFile('../../modcp-noplugin.zip')
for n in z.namelist():
    if n.endswith('.json') and '/' not in n and any(k in n for k in ('modernfix','fabric-rendering-v1','polydium','fabric-renderer-api','polytone')):
        print(n, re.findall(r'"injectors"[^}]*}', z.read(n).decode('utf8','replace')))
