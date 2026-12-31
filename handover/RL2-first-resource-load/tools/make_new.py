"""RL2: build src/new (and the broken variants) from src/old.
Every anchor must occur exactly once in its file. usage: make_new.py SRC_DIR"""
import os, sys

SRC = sys.argv[1]
OLD = os.path.join(SRC, 'old')

STORED_MOD_WRITES = '''// minecraft-web by chiikabu (https://github.com/chiikabu)

package net.minecraft.client.web.mods;

/**
 * RL2: a count of every write the tracking file system sees that may touch the stored mod folder
 * ({@link WebMods#DIR}, its files, or a folder above it). Two {@link #generation()} readings that are equal
 * and not -1 prove that no file under the folder was written, created, deleted or moved in between, so a
 * stored mod file read at both points has the same bytes. -1 means no tracker is installed yet and nothing
 * is proven. WebSaves' tracker is the only route to the file system once installed (it wraps the provider,
 * and the provider is only ever replaced by wrappers that delegate to it).
 */
public final class StoredModWrites {
	/** Same text as {@link WebMods#DIR}; kept literal so this class loads nothing else. */
	static final String DIR = "/config/mods";

	private static long count;
	private static boolean watching;
	private static boolean unproven;

	private StoredModWrites() {
	}

	/** Called once the tracking file system is the provider. */
	public static void startWatching() {
		watching = true;
	}

	public static long generation() {
		return watching && !unproven ? count : -1L;
	}

	/**
	 * A file or folder was moved to this path. An accessor opened before the move keeps writing to the moved
	 * file under its old path, which the tracker cannot see as a stored-mod write, so a move into the folder
	 * ends every proof for the rest of the session (generation() is -1 from then on). Nothing in the start-up
	 * sequence moves files into the folder; acceptLocal and the JS bridge write them in place.
	 */
	public static void movedTo(final String path) {
		if (path == null || mayTouch(path)) {
			unproven = true;
		}
		count++;
	}

	/** A write, create, delete or move at this (normalized) path; an unknown path counts. */
	public static void touched(final String path) {
		if (path == null || mayTouch(path)) {
			count++;
		}
	}

	/**
	 * True for the folder, each file directly in it, any folder above it, and any path with a . or ..
	 * segment or a backslash. False for paths deeper in the folder (the datapacks folder) and for WebMods'
	 * two bookkeeping files: a write there cannot change the bytes of a file directly in the folder.
	 */
	public static boolean mayTouch(final String path) {
		if (path.contains("/./") || path.contains("/../") || path.endsWith("/.") || path.endsWith("/..")
				|| path.startsWith("./") || path.startsWith("../") || path.equals(".") || path.equals("..")
				|| path.indexOf('\\\\') >= 0 || !path.startsWith("/")) {
			return true;
		}
		if (path.equals(DIR) || path.equals("/") || DIR.startsWith(path + "/")) {
			return true;
		}
		if (!path.startsWith(DIR + "/")) {
			return false;
		}
		String rest = path.substring(DIR.length() + 1);
		// shortcut: these two names are WebMods.STATE_FILE and MODPACKS_FILE; keep them in step if those move.
		return rest.indexOf('/') < 0 && !rest.equals("state.txt") && !rest.equals("modpacks.json");
	}
}
'''

def sub(text, old, new, fname):
    n = text.count(old)
    assert n == 1, (fname, n, old[:80])
    return text.replace(old, new)

# ---- WebSaves: feed StoredModWrites from the tracker ----
WS = [
    ('''			VirtualFileSystemProvider.setInstance(new TrackingVirtualFileSystem(current));
		}
	}''',
     '''			VirtualFileSystemProvider.setInstance(new TrackingVirtualFileSystem(current));
		}
		// RL2: every later file-system call goes through a tracker, so stored-mod writes are now counted.
		net.minecraft.client.web.mods.StoredModWrites.startWatching();
	}'''),
    ('''			VirtualFileAccessor inner = this.delegate.createAccessor(readable, writable, append);
			if (inner == null || !writable || !isCandidateRoot(this.path)) {''',
     '''			VirtualFileAccessor inner = this.delegate.createAccessor(readable, writable, append);
			if (inner != null && writable) {
				net.minecraft.client.web.mods.StoredModWrites.touched(this.path);
			}
			if (inner == null || !writable || !isCandidateRoot(this.path)) {'''),
    ('''			boolean created = this.delegate.createFile(name);
			if (created) {''',
     '''			boolean created = this.delegate.createFile(name);
			net.minecraft.client.web.mods.StoredModWrites.touched(childPath(this.path, name));
			if (created) {'''),
    ('''		public boolean createDirectory(final String name) {
			return this.delegate.createDirectory(name);
		}''',
     '''		public boolean createDirectory(final String name) {
			net.minecraft.client.web.mods.StoredModWrites.touched(childPath(this.path, name));
			return this.delegate.createDirectory(name);
		}'''),
    ('''			boolean deleted = this.delegate.delete();
			if (deleted) {''',
     '''			boolean deleted = this.delegate.delete();
			net.minecraft.client.web.mods.StoredModWrites.touched(this.path);
			if (deleted) {'''),
    ('''			boolean adopted = this.delegate.adopt(raw, newName);
			if (adopted) {''',
     '''			boolean adopted = this.delegate.adopt(raw, newName);
			net.minecraft.client.web.mods.StoredModWrites.movedTo(childPath(this.path, newName));
			net.minecraft.client.web.mods.StoredModWrites.touched(
				file instanceof TrackingVirtualFile ? ((TrackingVirtualFile) file).path : null);
			if (adopted) {'''),
    ('''		TrackingVirtualFileAccessor(final VirtualFileAccessor delegate, final String path) {
			this.delegate = delegate;
			this.path = path;
		}''',
     '''		private final boolean storedMod;

		TrackingVirtualFileAccessor(final VirtualFileAccessor delegate, final String path) {
			this.delegate = delegate;
			this.path = path;
			this.storedMod = path == null || net.minecraft.client.web.mods.StoredModWrites.mayTouch(path);
		}'''),
    ('''			int start = this.delegate.tell();
			int prevSize = this.delegate.size();
			this.delegate.write(buffer, offset, length);''',
     '''			int start = this.delegate.tell();
			int prevSize = this.delegate.size();
			if (this.storedMod) {
				net.minecraft.client.web.mods.StoredModWrites.touched(null);
			}
			this.delegate.write(buffer, offset, length);'''),
    ('''			int prevSize = this.delegate.size();
			this.delegate.resize(size);''',
     '''			int prevSize = this.delegate.size();
			if (this.storedMod) {
				net.minecraft.client.web.mods.StoredModWrites.touched(null);
			}
			this.delegate.resize(size);'''),
]

# ---- WebMods: scanStorage asks for the stored result ----
WM = [
    ('''				ModJarInspector.ModInfo info;
				try {
					bytes = WebSaves.readFile(DIR + "/" + name);
					if (bytes == null || bytes.length == 0) {
						mods.put(name, unreadableMod(name, "Mod file is empty or could not be read"));
						continue;
					}
					info = ModJarInspector.inspect(name, bytes);''',
     '''				ModJarInspector.ModInfo info;
				try {
					// RL2: read before the file, so an equal reading next scan proves the same bytes.
					long writes = StoredModWrites.generation();
					bytes = WebSaves.readFile(DIR + "/" + name);
					if (bytes == null || bytes.length == 0) {
						mods.put(name, unreadableMod(name, "Mod file is empty or could not be read"));
						continue;
					}
					info = ModJarInspector.inspectStored(name, bytes, writes);'''),
]

# ---- ModJarInspector: the stored-result table ----
MJ_BASE = [
    ('''	/** Inspect a {@code .js}, {@code .mjs}, {@code .mcmod.zip}, {@code .zip}, or {@code .jar} mod. */
	public static ModInfo inspect(final String rawFilename, final byte[] bytes) {''',
     '''	/**
	 * RL2: the last {@link #inspect} result per stored mod file name, with the {@link StoredModWrites}
	 * reading taken before that file was read, its length, and the S34 records inspect made for it.
	 * A11's fold scans the mod folder before the first resource load and install() scans it again about
	 * 30 s later; with no write to the folder in between, both read the same bytes, and inspect (a pure
	 * function of name and bytes) gives an equal result. ModInfo is immutable, so the same object is handed back.
	 */
	private static final class StoredInspect {
		final long writes;
		final int length;
		final ModInfo info;
		final Map<Integer, int[]> blockstateFree;

		StoredInspect(final long writes, final int length, final ModInfo info, final Map<Integer, int[]> blockstateFree) {
			this.writes = writes;
			this.length = length;
			this.info = info;
			this.blockstateFree = blockstateFree;
		}
	}

	private static final Map<String, StoredInspect> storedInspects = new HashMap<>();

	/**
	 * {@link #inspect} for a file of the stored mod folder. {@code writes} is the {@link StoredModWrites}
	 * reading taken just before {@code bytes} were read (-1: nothing proven, always inspects).
	 */
	public static ModInfo inspectStored(final String name, final byte[] bytes, final long writes) {
		StoredInspect known = storedInspects.remove(name);
		if (STORED_REUSE_OK) {
			// The S34 records go to this array, as inspect on it would have made them.
			if (known.blockstateFree != null) {
				blockstateFreeNestedJars.put(bytes, new HashMap<>(known.blockstateFree));
			}
			storedInspects.put(name, known);
			return known.info;
		}
		ModInfo info = inspect(name, bytes);
		if (writes >= 0 && bytes != null) {
			Map<Integer, int[]> free = blockstateFreeNestedJars.get(bytes);
			storedInspects.put(name, new StoredInspect(writes, bytes.length, info, free == null ? null : new HashMap<>(free)));
		}
		return info;
	}

	/** Inspect a {@code .js}, {@code .mjs}, {@code .mcmod.zip}, {@code .zip}, or {@code .jar} mod. */
	public static ModInfo inspect(final String rawFilename, final byte[] bytes) {'''),
]

COND = {
    'new': 'known != null && writes >= 0 && known.writes == writes && bytes != null && known.length == bytes.length',
    'brokenNoWrites': 'known != null && bytes != null && known.length == bytes.length',          # ignores the write count
    'brokenNoRecords': 'known != null && writes >= 0 && known.writes == writes && bytes != null && known.length == bytes.length',
    'brokenTracker': 'known != null && writes >= 0 && known.writes == writes && bytes != null && known.length == bytes.length',
}

def build(variant):
    out = os.path.join(SRC, variant); os.makedirs(out, exist_ok=True)
    ws = open(os.path.join(OLD, 'WebSaves.java'), encoding='utf8').read()
    for a, b in WS:
        if variant == 'brokenTracker' and 'this.delegate.write(buffer' in a:
            continue  # broken: appended writes are not counted
        ws = sub(ws, a, b, 'WebSaves')
    wm = open(os.path.join(OLD, 'WebMods.java'), encoding='utf8').read()
    for a, b in WM: wm = sub(wm, a, b, 'WebMods')
    mj = open(os.path.join(OLD, 'ModJarInspector.java'), encoding='utf8').read()
    for a, b in MJ_BASE:
        b = b.replace('STORED_REUSE_OK', COND[variant])
        if variant == 'brokenNoRecords':  # broken: the S34 records are not handed to the new array
            b = b.replace('if (known.blockstateFree != null) {', 'if (false) {')
        mj = sub(mj, a, b, 'ModJarInspector')
    for n, t in (('WebSaves.java', ws), ('WebMods.java', wm), ('ModJarInspector.java', mj), ('StoredModWrites.java', STORED_MOD_WRITES)):
        open(os.path.join(out, n), 'w', encoding='utf8', newline='\n').write(t)
    print(variant, 'ok')

for v in COND: build(v)
