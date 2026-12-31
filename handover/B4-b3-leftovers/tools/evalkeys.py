"""Print the top-level keys of the mixcount EVAL line in a run log. Usage: python evalkeys.py <log>"""
import json, sys
for line in open(sys.argv[1], encoding='utf-8', errors='replace'):
    if line.startswith('EVAL {"errors"'):
        d = json.loads(line[5:])
        for k, v in d.items():
            print(k, type(v).__name__, str(v)[:400])
        break
