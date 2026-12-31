# B4 diagnostics only, never delivered. DEBUG_CLASSES="jar-glob=class/path,..." adds jobs whose ported bytes are
# compiled from ports/src-debug (build-src.ps1 with SRC_DIR=src-debug writes ports/classes-debug).
import os


def debug_jobs():
    out = []
    for x in filter(None, os.environ.get('DEBUG_CLASSES', '').split(',')):
        jar, path = x.split('=')
        out.append(dict(id='debug-cls-' + path.rsplit('/', 1)[-1], jar=jar, cls=path + '.class',
                        compiled='../classes-debug/' + path + '.class', name='DEBUG ONLY class ' + path, spec=''))
    return out
