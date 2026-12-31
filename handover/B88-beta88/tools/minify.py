"""minify.py SRC OUT [--map]: minify a Webcraft script exactly as the release does (asset_pack.js_minify_args_for: -c directives=false,passes=3,inline=false -m),
with the repo's own UglifyJS (read-only copy in the beta.84 clone) under KiroCrew.exe as Node."""
import subprocess, sys, os
U = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src\build\teavm\source\core\node_modules\uglify-js\bin\uglifyjs'
NODE = r'C:\Program Files\KiroCrew\KiroCrew.exe'
def minify(src, out, smap=False):
    cmd = [NODE, U, src, '-c', 'directives=false,passes=3,inline=false', '-m', '-o', out]
    if smap: cmd += ['--source-map', 'url=none,names=true']
    r = subprocess.run(cmd, env=dict(os.environ, ELECTRON_RUN_AS_NODE='1'), capture_output=True, text=True)
    if r.returncode: raise SystemExit('uglify failed: ' + r.stderr[-2000:])
    return out
if __name__ == '__main__':
    minify(sys.argv[1], sys.argv[2], '--map' in sys.argv); print('ok', os.path.getsize(sys.argv[2]))
