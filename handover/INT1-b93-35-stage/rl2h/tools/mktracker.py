"""RL2: cut WebSaves' tracker classes (verbatim) out of a variant's WebSaves.java into a compilable
desktop copy, with the helpers they call. usage: mktracker.py VARIANT_DIR OUT_DIR"""
import os, re, sys
src = open(os.path.join(sys.argv[1], 'WebSaves.java'), encoding='utf8').read()
a = src.index('\tprivate static final class TrackingVirtualFileSystem implements VirtualFileSystem {')
b = src.index('\tstatic boolean pieceChanged(')
body = src[a:b]
def fn(name):
    m = re.search(r'\n\t(?:private )?static [\w<>\[\]]+ ' + name + r'\(.*?\n\t}\n', src, re.S)
    assert m, name
    return m.group(0)
helpers = fn('normalizePath') + fn('childPath') + fn('isCandidateRoot')
roots = re.search(r'\tprivate static final String\[\] ROOTS = .*?;\n', src).group(0)
consts = ''.join(re.search(r'\tstatic final String %s = .*?;\n' % k, src).group(0) for k in ('SAVES', 'PACKS', 'CONFIG'))
consts += ''.join(re.search(r'\t(?:private )?static final String %s = .*?;\n' % k, src).group(0) for k in ('DOWNLOADS', 'SCHEMATICS'))
out = '''package net.minecraft.client.web;

import org.teavm.runtime.fs.VirtualFile;
import org.teavm.runtime.fs.VirtualFileAccessor;
import org.teavm.runtime.fs.VirtualFileSystem;
import java.io.IOException;

/** Desktop copy of WebSaves' tracker (classes cut verbatim by RL2 tools/mktracker.py). */
public final class WebSaves {
''' + consts + roots + '''
	static int dirtyCalls;
	static boolean gameData(final String path) { return false; }
	static void markFullDirty(final String path) { dirtyCalls++; }
	static void markDirtyBounds(final String path, final int s, final long e) { dirtyCalls++; }
	static void markAllFullDirty() { dirtyCalls++; }
	public static VirtualFileSystem track(final VirtualFileSystem fs) {
		net.minecraft.client.web.mods.StoredModWrites.startWatching();
		return new TrackingVirtualFileSystem(fs);
	}
''' + helpers + body + '}\n'
os.makedirs(sys.argv[2], exist_ok=True)
open(os.path.join(sys.argv[2], 'WebSaves.java'), 'w', encoding='utf8', newline='\n').write(out)
print('tracker copy', len(body), 'chars')
