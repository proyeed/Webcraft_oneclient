package net.minecraft.client.web;

import org.teavm.runtime.fs.VirtualFile;
import org.teavm.runtime.fs.VirtualFileAccessor;
import org.teavm.runtime.fs.VirtualFileSystem;
import java.io.IOException;

/** Desktop copy of WebSaves' tracker (classes cut verbatim by RL2 tools/mktracker.py). */
public final class WebSaves {
	static final String SAVES = "/saves";
	static final String PACKS = "/resourcepacks";
	static final String CONFIG = "/config";
	static final String DOWNLOADS = "/downloads";
	static final String SCHEMATICS = "/schematics";
	private static final String[] ROOTS = {CONFIG, SAVES, PACKS, DOWNLOADS, SCHEMATICS};

	static int dirtyCalls;
	static boolean gameData(final String path) { return false; }
	static void markFullDirty(final String path) { dirtyCalls++; }
	static void markDirtyBounds(final String path, final int s, final long e) { dirtyCalls++; }
	static void markAllFullDirty() { dirtyCalls++; }
	public static VirtualFileSystem track(final VirtualFileSystem fs) {
		net.minecraft.client.web.mods.StoredModWrites.startWatching();
		return new TrackingVirtualFileSystem(fs);
	}

	static String normalizePath(final String path) {
		if (path == null || path.isEmpty()) {
			return "/";
		}
		int len = path.length();
		if (path.charAt(0) == '/' && (len == 1 || path.charAt(len - 1) != '/') && path.indexOf("//") < 0) {
			return path;
		}
		StringBuilder sb = new StringBuilder(len + 1);
		sb.append('/');
		boolean prevSlash = true;
		for (int i = 0; i < len; i++) {
			char c = path.charAt(i);
			if (c == '/') {
				if (!prevSlash) {
					sb.append('/');
					prevSlash = true;
				}
			} else {
				sb.append(c);
				prevSlash = false;
			}
		}
		int outLen = sb.length();
		if (outLen > 1 && sb.charAt(outLen - 1) == '/') {
			sb.setLength(outLen - 1);
		}
		return sb.toString();
	}

	private static String childPath(final String dir, final String name) {
		if (name == null || name.isEmpty()) {
			return dir;
		}
		return dir.equals("/") ? "/" + name : dir + "/" + name;
	}

	static boolean isCandidateRoot(final String path) {
		for (String root : ROOTS) {
			if (path.startsWith(root + "/")) {
				return true;
			}
		}
		return gameData(path);
	}
	private static final class TrackingVirtualFileSystem implements VirtualFileSystem {
		private final VirtualFileSystem delegate;

		TrackingVirtualFileSystem(final VirtualFileSystem delegate) {
			this.delegate = delegate;
		}

		@Override
		public String getUserDir() {
			return this.delegate.getUserDir();
		}

		@Override
		public VirtualFile getFile(final String path) {
			VirtualFile inner = this.delegate.getFile(path);
			return inner == null ? null : new TrackingVirtualFile(inner, normalizePath(path));
		}

		@Override
		public boolean isWindows() {
			return this.delegate.isWindows();
		}

		@Override
		public String canonicalize(final String path) {
			return this.delegate.canonicalize(path);
		}
	}

	private static final class TrackingVirtualFile implements VirtualFile {
		final VirtualFile delegate;
		final String path;

		TrackingVirtualFile(final VirtualFile delegate, final String path) {
			this.delegate = delegate;
			this.path = path;
		}

		@Override
		public String getName() {
			return this.delegate.getName();
		}

		@Override
		public boolean isDirectory() {
			return this.delegate.isDirectory();
		}

		@Override
		public boolean isFile() {
			return this.delegate.isFile();
		}

		@Override
		public String[] listFiles() {
			return this.delegate.listFiles();
		}

		@Override
		public VirtualFileAccessor createAccessor(final boolean readable, final boolean writable, final boolean append) {
			VirtualFileAccessor inner = this.delegate.createAccessor(readable, writable, append);
			if (inner != null && writable) {
				net.minecraft.client.web.mods.StoredModWrites.touched(this.path);
			}
			if (inner == null || !writable || !isCandidateRoot(this.path)) {
				return inner;
			}
			if (!append) {
				markFullDirty(this.path);
			}
			return new TrackingVirtualFileAccessor(inner, this.path);
		}

		@Override
		public boolean createFile(final String name) throws IOException {
			boolean created = this.delegate.createFile(name);
			net.minecraft.client.web.mods.StoredModWrites.touched(childPath(this.path, name));
			if (created) {
				markFullDirty(childPath(this.path, name));
			}
			return created;
		}

		@Override
		public boolean createDirectory(final String name) {
			net.minecraft.client.web.mods.StoredModWrites.touched(childPath(this.path, name));
			return this.delegate.createDirectory(name);
		}

		@Override
		public boolean delete() {
			boolean deleted = this.delegate.delete();
			net.minecraft.client.web.mods.StoredModWrites.touched(this.path);
			if (deleted) {
				markFullDirty(this.path);
			}
			return deleted;
		}

		@Override
		public boolean adopt(final VirtualFile file, final String newName) {
			VirtualFile raw = file instanceof TrackingVirtualFile ? ((TrackingVirtualFile) file).delegate : file;
			boolean isDir = raw != null && raw.isDirectory();
			boolean adopted = this.delegate.adopt(raw, newName);
			net.minecraft.client.web.mods.StoredModWrites.movedTo(childPath(this.path, newName));
			net.minecraft.client.web.mods.StoredModWrites.touched(
				file instanceof TrackingVirtualFile ? ((TrackingVirtualFile) file).path : null);
			if (adopted) {
				if (isDir) {
					markAllFullDirty();
				} else {
					markFullDirty(childPath(this.path, newName));
					if (file instanceof TrackingVirtualFile) {
						markFullDirty(((TrackingVirtualFile) file).path);
					}
				}
			}
			return adopted;
		}

		@Override
		public boolean canRead() {
			return this.delegate.canRead();
		}

		@Override
		public boolean canWrite() {
			return this.delegate.canWrite();
		}

		@Override
		public long lastModified() {
			return this.delegate.lastModified();
		}

		@Override
		public boolean setLastModified(final long time) {
			return this.delegate.setLastModified(time);
		}

		@Override
		public boolean setReadOnly(final boolean readOnly) {
			return this.delegate.setReadOnly(readOnly);
		}

		@Override
		public int length() {
			return this.delegate.length();
		}
	}

	private static final class TrackingVirtualFileAccessor implements VirtualFileAccessor {
		private final VirtualFileAccessor delegate;
		private final String path;

		private final boolean storedMod;

		TrackingVirtualFileAccessor(final VirtualFileAccessor delegate, final String path) {
			this.delegate = delegate;
			this.path = path;
			this.storedMod = path == null || net.minecraft.client.web.mods.StoredModWrites.mayTouch(path);
		}

		@Override
		public int read(final byte[] buffer, final int offset, final int length) throws IOException {
			return this.delegate.read(buffer, offset, length);
		}

		@Override
		public void write(final byte[] buffer, final int offset, final int length) throws IOException {
			int start = this.delegate.tell();
			int prevSize = this.delegate.size();
			if (this.storedMod) {
				net.minecraft.client.web.mods.StoredModWrites.touched(null);
			}
			this.delegate.write(buffer, offset, length);
			if (length > 0) {
				int rangeStart = Math.max(0, Math.min(start, prevSize));
				long rangeEnd = (long) start + (long) length;
				markDirtyBounds(this.path, rangeStart, rangeEnd);
			} else if (start > prevSize) {
				markDirtyBounds(this.path, Math.max(0, prevSize), (long) start);
			}
		}

		@Override
		public int tell() throws IOException {
			return this.delegate.tell();
		}

		@Override
		public void seek(final int pos) throws IOException {
			this.delegate.seek(pos);
		}

		@Override
		public void skip(final int amount) throws IOException {
			this.delegate.skip(amount);
		}

		@Override
		public int size() throws IOException {
			return this.delegate.size();
		}

		@Override
		public void resize(final int size) throws IOException {
			int prevSize = this.delegate.size();
			if (this.storedMod) {
				net.minecraft.client.web.mods.StoredModWrites.touched(null);
			}
			this.delegate.resize(size);
			if (size < prevSize) {
				if (size <= 0) {
					markFullDirty(this.path);
				} else {
					markDirtyBounds(this.path, Math.max(0, size - 1), (long) prevSize);
				}
			} else if (size > prevSize) {
				markDirtyBounds(this.path, Math.max(0, prevSize), (long) size);
			}
		}

		@Override
		public void close() throws IOException {
			this.delegate.close();
		}

		@Override
		public void flush() throws IOException {
			this.delegate.flush();
		}
	}

}
