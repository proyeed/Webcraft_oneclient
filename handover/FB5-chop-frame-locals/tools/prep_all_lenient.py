"""FB1: the lenient JSON reader prep_all.py uses (comments, trailing commas)."""
import json, re
def lenient(t):
    try: return json.loads(t, strict=False)
    except Exception: pass
    t = re.sub(r'("(?:[^"\\]|\\.)*")|/\*.*?\*/|//[^\n]*', lambda m: m.group(1) or '', t, flags=re.S); t = re.sub(r',\s*([}\]])', r'\1', t)
    return json.loads(t, strict=False)
