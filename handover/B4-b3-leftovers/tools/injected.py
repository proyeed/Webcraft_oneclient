"""Print a mod's loom injected interfaces (fabric.mod.json custom.loom:injected_interfaces). Usage: python injected.py <jar glob>"""
import sys, glob, json, zipfile
for j in glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\\' + sys.argv[1]):
    m = json.loads(zipfile.ZipFile(j).read('fabric.mod.json'))
    for k, v in (m.get('custom', {}).get('loom:injected_interfaces', {}) or {}).items():
        print(k, '->', v)
