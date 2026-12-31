"""RL2: write RL2-stored-inspect.patch (git format, against the ENG1 staged tree) from src/old -> src/new."""
import difflib, os, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'target_teavm_263/src/main/java/net/minecraft/client/web/'
FILES = [('WebSaves.java', BASE + 'WebSaves.java'), ('WebMods.java', BASE + 'mods/WebMods.java'),
         ('ModJarInspector.java', BASE + 'mods/ModJarInspector.java')]
out = []
for f, repo in FILES:
    a = open(os.path.join(D, 'src', 'old', f), encoding='utf8').read().splitlines(True)
    b = open(os.path.join(D, 'src', 'new', f), encoding='utf8').read().splitlines(True)
    out.append('diff --git a/%s b/%s\n' % (repo, repo))
    out.extend(difflib.unified_diff(a, b, 'a/' + repo, 'b/' + repo, n=3))
nf = BASE + 'mods/StoredModWrites.java'
b = open(os.path.join(D, 'src', 'new', 'StoredModWrites.java'), encoding='utf8').read().splitlines(True)
out.append('diff --git a/%s b/%s\nnew file mode 100644\n--- /dev/null\n+++ b/%s\n@@ -0,0 +1,%d @@\n' % (nf, nf, nf, len(b)))
out.extend('+' + l for l in b)
p = os.path.join(D, 'RL2-stored-inspect.patch')
open(p, 'w', encoding='utf8', newline='\n').write(''.join(out))
print('wrote', p)
