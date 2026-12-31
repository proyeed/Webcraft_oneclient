// minecraft-web by chiikabu (https://github.com/chiikabu)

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
				|| path.indexOf('\\') >= 0 || !path.startsWith("/")) {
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
