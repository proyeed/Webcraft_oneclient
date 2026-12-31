"""Compile-check task C sources and list the entries they would make (no HTML build, no lock needed)."""
import importlib.util, sys
spec = importlib.util.spec_from_file_location('cb', '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-C\\tools\\c-build.py')
cb = importlib.util.module_from_spec(spec); spec.loader.exec_module(cb)
cb.compile_src()
for e in cb.c_entries(): print(e['length'], e['name'][:120])
