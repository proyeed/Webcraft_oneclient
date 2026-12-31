"""SPL1: run verdicts-b33.py with FLAGS JSON built here (avoids PowerShell 5.1 stripping quotes from native args).
usage: python runverdicts.py false|true"""
import sys, runpy, os, json
f = sys.argv[1] == 'true'
sys.argv = [os.path.join(os.path.dirname(__file__), 'verdicts-b33.py'), json.dumps({'SODIUM_PREFIXED_WRITER': f}), 'verdicts-f%s.json' % sys.argv[1]]
print('argv:', sys.argv[1:])
runpy.run_path(sys.argv[0], run_name='__main__')
