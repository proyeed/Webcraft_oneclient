package org.lwjgl.stb;

import java.io.*;
import java.nio.ByteBuffer;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.zip.CRC32;
import java.util.zip.Deflater;
import java.util.zip.Inflater;

/**
 * Webcraft (FRZ1): keeps each stbtt_GetGlyphSDF result in the game's config folder, which Webcraft keeps in the browser
 * between starts, so a later start reads the exact bytes this stand-in computed before instead of computing them again.
 * Key: font bytes (length + CRC32 of all of info.data, font offset), glyph, scale bits, padding, onedge, distance
 * scale bits, and VERSION (bump it whenever the SDF code changes). A file is used only when its header matches the key and
 * box exactly and the stored CRC32 of the pixels matches after inflating; anything else is computed live (and rewritten).
 * Any I/O error is ignored: the cache can only skip work, never change a result.
 */
final class SdfCache {
    static final int VERSION = 1, MAGIC = 0x53444631; // "SDF1"
    static final File DIR = new File("config", "webcraft-stbsdf-v" + VERSION);
    static final Map<STBTTFontinfo, String> FONT_KEYS = new IdentityHashMap<>();
    static int calls, hits;
    static long livePx, liveNs, hitNs;

    static synchronized String fontKey(STBTTFontinfo info) {
        String k = FONT_KEYS.get(info);
        if (k != null) return k;
        ByteBuffer b = info.data.duplicate();
        b.position(0);
        int len = b.remaining();
        CRC32 crc = new CRC32();
        byte[] chunk = new byte[8192];
        while (b.hasRemaining()) {
            int n = Math.min(chunk.length, b.remaining());
            b.get(chunk, 0, n);
            crc.update(chunk, 0, n);
        }
        k = Integer.toHexString(len) + "-" + Long.toHexString(crc.getValue()) + "-" + Integer.toHexString(info.fontstart);
        FONT_KEYS.put(info, k);
        return k;
    }

    static File file(STBTTFontinfo info, float scale, int glyph, int padding, byte onedge, float pds) {
        return new File(new File(DIR, fontKey(info)), glyph + "-" + Integer.toHexString(Float.floatToIntBits(scale)) + "-" + padding + "-"
                + (onedge & 0xFF) + "-" + Integer.toHexString(Float.floatToIntBits(pds)) + ".sdf");
    }

    static byte[] get(STBTTFontinfo info, float scale, int glyph, int padding, byte onedge, float pds, int ix0, int iy0, int w, int h) {
        try {
            File f = file(info, scale, glyph, padding, onedge, pds);
            if (!f.isFile()) return null;
            byte[] raw;
            try (DataInputStream in = new DataInputStream(new BufferedInputStream(new FileInputStream(f)))) {
                if (in.readInt() != MAGIC || in.readInt() != glyph || in.readInt() != Float.floatToIntBits(scale) || in.readInt() != padding
                        || in.readInt() != (onedge & 0xFF) || in.readInt() != Float.floatToIntBits(pds)
                        || in.readInt() != ix0 || in.readInt() != iy0 || in.readInt() != w || in.readInt() != h) return null;
                long want = in.readLong();
                int clen = in.readInt();
                if (clen < 0 || clen > w * h + 1024) return null;
                byte[] c = new byte[clen];
                in.readFully(c);
                Inflater inf = new Inflater();
                inf.setInput(c);
                raw = new byte[w * h];
                int got = 0;
                while (got < raw.length && !inf.finished()) {
                    int n = inf.inflate(raw, got, raw.length - got);
                    if (n == 0 && (inf.needsInput() || inf.needsDictionary())) break;
                    got += n;
                }
                inf.end();
                if (got != raw.length) return null;
                CRC32 crc = new CRC32();
                crc.update(raw, 0, raw.length);
                if (crc.getValue() != want) return null;
            }
            return raw;
        } catch (Throwable t) {
            return null;
        }
    }

    static void put(STBTTFontinfo info, float scale, int glyph, int padding, byte onedge, float pds, int ix0, int iy0, int w, int h, byte[] pix) {
        try {
            File f = file(info, scale, glyph, padding, onedge, pds);
            File dir = f.getParentFile();
            if (!dir.isDirectory() && !dir.mkdirs()) return;
            Deflater def = new Deflater(Deflater.BEST_SPEED);
            def.setInput(pix);
            def.finish();
            ByteArrayOutputStream bo = new ByteArrayOutputStream(pix.length / 4 + 64);
            byte[] buf = new byte[8192];
            while (!def.finished()) {
                int n = def.deflate(buf);
                if (n == 0 && def.needsInput()) break;
                bo.write(buf, 0, n);
            }
            def.end();
            CRC32 crc = new CRC32();
            crc.update(pix, 0, pix.length);
            File tmp = new File(dir, f.getName() + ".tmp");
            try (DataOutputStream out = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(tmp)))) {
                out.writeInt(MAGIC); out.writeInt(glyph); out.writeInt(Float.floatToIntBits(scale)); out.writeInt(padding);
                out.writeInt(onedge & 0xFF); out.writeInt(Float.floatToIntBits(pds));
                out.writeInt(ix0); out.writeInt(iy0); out.writeInt(w); out.writeInt(h);
                out.writeLong(crc.getValue());
                out.writeInt(bo.size());
                bo.writeTo(out);
            }
            if (f.exists()) f.delete();
            if (!tmp.renameTo(f)) tmp.delete();
        } catch (Throwable t) {
            // the cache only skips work; a failed write leaves the next start computing live
        }
    }

    static synchronized void count(boolean hit, int px, long ns) {
        calls++;
        if (hit) { hits++; hitNs += ns; } else { livePx += px; liveNs += ns; }
        if (calls % 94 == 0) {
            System.out.println("[FRZ1] stbtt_GetGlyphSDF: " + calls + " call(s), computed " + (calls - hits) + " (" + livePx + " px, "
                    + liveNs / 1000000 + " ms), read from " + DIR.getPath() + " " + hits + " (" + hitNs / 1000000 + " ms)");
        }
    }
}
