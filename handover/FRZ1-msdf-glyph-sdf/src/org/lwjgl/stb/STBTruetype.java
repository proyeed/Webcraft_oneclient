package org.lwjgl.stb;

import java.nio.ByteBuffer;
import java.util.Arrays;
import org.lwjgl.system.MemoryUtil;

/**
 * Webcraft stand-in for LWJGL's STBTruetype (native stb_truetype is not available in the browser JVM).
 * A pure-Java port of the stb_truetype functions PolyCompose's font/StbFonts uses, following stb_truetype 1.26:
 * TrueType (glyf) outlines incl. composite glyphs, cmap formats 0/4/6/12/13, hmtx, kern table and GPOS pair kerning,
 * an exact-area anti-aliased rasterizer and signed distance fields.
 * CFF/OpenType-CFF outlines (.otf) via Cff (port of stb's Type 2 charstring interpreter).
 */
public class STBTruetype {
    public static final byte STBTT_vmove = 1, STBTT_vline = 2, STBTT_vcurve = 3, STBTT_vcubic = 4;

    // ---- big-endian readers ----
    static int u8(ByteBuffer b, int o) { return b.get(o) & 0xFF; }
    static int u16(ByteBuffer b, int o) { return ((b.get(o) & 0xFF) << 8) | (b.get(o + 1) & 0xFF); }
    static int s16(ByteBuffer b, int o) { return (short) u16(b, o); }
    static int u32(ByteBuffer b, int o) { return (u16(b, o) << 16) | u16(b, o + 2); }
    static boolean tag(ByteBuffer b, int o, String t) {
        return b.get(o) == t.charAt(0) && b.get(o + 1) == t.charAt(1) && b.get(o + 2) == t.charAt(2) && b.get(o + 3) == t.charAt(3);
    }

    static int findTable(ByteBuffer b, int fontstart, String t) {
        int num = u16(b, fontstart + 4), dir = fontstart + 12;
        for (int i = 0; i < num; i++) {
            int loc = dir + 16 * i;
            if (tag(b, loc, t)) return u32(b, loc + 8);
        }
        return 0;
    }

    static boolean isFont(ByteBuffer b, int o) {
        int t = u32(b, o);
        return t == 0x00010000 || tag(b, o, "1\0\0\0") || tag(b, o, "typ1") || tag(b, o, "OTTO") || tag(b, o, "true");
    }

    public static int stbtt_GetFontOffsetForIndex(ByteBuffer data, int index) {
        if (isFont(data, 0)) return index == 0 ? 0 : -1;
        if (tag(data, 0, "ttcf")) {
            int v = u32(data, 4);
            if (v == 0x00010000 || v == 0x00020000) {
                int n = u32(data, 8);
                if (index >= n) return -1;
                return u32(data, 12 + index * 4);
            }
        }
        return -1;
    }

    public static int stbtt_GetNumberOfFonts(ByteBuffer data) {
        if (isFont(data, 0)) return 1;
        if (tag(data, 0, "ttcf")) return u32(data, 8);
        return 0;
    }

    public static boolean stbtt_InitFont(STBTTFontinfo info, ByteBuffer data, int offset) {
        ByteBuffer b = data.duplicate();
        b.position(0);
        b = b.slice(data.position(), data.remaining());
        info.data = b;
        info.fontstart = offset;
        int cmap = findTable(b, offset, "cmap");
        info.loca = findTable(b, offset, "loca");
        info.head = findTable(b, offset, "head");
        info.glyf = findTable(b, offset, "glyf");
        info.hhea = findTable(b, offset, "hhea");
        info.hmtx = findTable(b, offset, "hmtx");
        info.kern = findTable(b, offset, "kern");
        info.gpos = findTable(b, offset, "GPOS");
        info.cff = findTable(b, offset, "CFF ");
        if (cmap == 0 || info.head == 0 || info.hhea == 0 || info.hmtx == 0) return false;
        if (info.glyf != 0 && info.loca == 0) return false;
        int maxp = findTable(b, offset, "maxp");
        info.numGlyphs = maxp != 0 ? u16(b, maxp + 4) : 0xFFFF;
        if (info.glyf == 0) {
            if (info.cff == 0 || !Cff.init(info, info.cff)) return false;
        }
        info.indexMap = 0;
        int numTables = u16(b, cmap + 2);
        for (int i = 0; i < numTables; i++) {
            int rec = cmap + 4 + 8 * i;
            int platform = u16(b, rec), enc = u16(b, rec + 2);
            if (platform == 3 && (enc == 1 || enc == 10)) info.indexMap = cmap + u32(b, rec + 4);
            else if (platform == 0 && info.indexMap == 0) info.indexMap = cmap + u32(b, rec + 4);
        }
        if (info.indexMap == 0) return false;
        info.indexToLocFormat = u16(b, info.head + 50);
        return true;
    }

    public static int stbtt_FindGlyphIndex(STBTTFontinfo info, int cp) {
        ByteBuffer b = info.data;
        int m = info.indexMap;
        int format = u16(b, m);
        if (format == 0) {
            int bytes = u16(b, m + 2);
            return cp < bytes - 6 ? u8(b, m + 6 + cp) : 0;
        } else if (format == 6) {
            int first = u16(b, m + 6), count = u16(b, m + 8);
            return cp >= first && cp < first + count ? u16(b, m + 10 + (cp - first) * 2) : 0;
        } else if (format == 4) {
            if (cp > 0xFFFF) return 0;
            int segcount = u16(b, m + 6) >> 1;
            int searchRange = u16(b, m + 8) >> 1, entrySelector = u16(b, m + 10), rangeShift = u16(b, m + 12) >> 1;
            int endCount = m + 14, search = endCount;
            if (cp >= u16(b, search + rangeShift * 2)) search += rangeShift * 2;
            search -= 2;
            while (entrySelector != 0) {
                searchRange >>= 1;
                int end = u16(b, search + searchRange * 2);
                if (cp > end) search += searchRange * 2;
                --entrySelector;
            }
            search += 2;
            int item = (search - endCount) >> 1;
            int start = u16(b, m + 14 + segcount * 2 + 2 + 2 * item);
            int last = u16(b, endCount + 2 * item);
            if (cp < start || cp > last) return 0;
            int offset = u16(b, m + 14 + segcount * 6 + 2 + 2 * item);
            if (offset == 0) return (cp + s16(b, m + 14 + segcount * 4 + 2 + 2 * item)) & 0xFFFF;
            return u16(b, offset + (cp - start) * 2 + m + 14 + segcount * 6 + 2 + 2 * item);
        } else if (format == 12 || format == 13) {
            int ngroups = u32(b, m + 12);
            int low = 0, high = ngroups;
            while (low < high) {
                int mid = low + ((high - low) >> 1);
                int s = u32(b, m + 16 + mid * 12), e = u32(b, m + 16 + mid * 12 + 4);
                if (cp < s) high = mid;
                else if (cp > e) low = mid + 1;
                else {
                    int g = u32(b, m + 16 + mid * 12 + 8);
                    return format == 12 ? g + cp - s : g;
                }
            }
            return 0;
        }
        return 0;
    }

    public static float stbtt_ScaleForPixelHeight(STBTTFontinfo info, float height) {
        int fheight = s16(info.data, info.hhea + 4) - s16(info.data, info.hhea + 6);
        return height / fheight;
    }

    public static float stbtt_ScaleForMappingEmToPixels(STBTTFontinfo info, float pixels) {
        int unitsPerEm = u16(info.data, info.head + 18);
        return pixels / unitsPerEm;
    }

    public static void stbtt_GetFontVMetrics(STBTTFontinfo info, int[] ascent, int[] descent, int[] lineGap) {
        if (ascent != null) ascent[0] = s16(info.data, info.hhea + 4);
        if (descent != null) descent[0] = s16(info.data, info.hhea + 6);
        if (lineGap != null) lineGap[0] = s16(info.data, info.hhea + 8);
    }

    public static void stbtt_GetGlyphHMetrics(STBTTFontinfo info, int glyph, int[] advance, int[] lsb) {
        int numLong = u16(info.data, info.hhea + 34);
        if (glyph < numLong) {
            if (advance != null) advance[0] = s16(info.data, info.hmtx + 4 * glyph);
            if (lsb != null) lsb[0] = s16(info.data, info.hmtx + 4 * glyph + 2);
        } else {
            if (advance != null) advance[0] = s16(info.data, info.hmtx + 4 * (numLong - 1));
            if (lsb != null) lsb[0] = s16(info.data, info.hmtx + 4 * numLong + 2 * (glyph - numLong));
        }
    }

    public static void stbtt_GetCodepointHMetrics(STBTTFontinfo info, int cp, int[] advance, int[] lsb) {
        stbtt_GetGlyphHMetrics(info, stbtt_FindGlyphIndex(info, cp), advance, lsb);
    }

    // ---- kerning ----
    static int kernTable(STBTTFontinfo info, int g1, int g2) {
        ByteBuffer b = info.data;
        int k = info.kern;
        if (k == 0) return 0;
        if (u16(b, k + 2) < 1) return 0;
        if (u16(b, k + 8) != 1) return 0;
        int l = 0, r = u16(b, k + 10) - 1, needle = (g1 << 16) | g2;
        while (l <= r) {
            int mid = (l + r) >> 1;
            int straw = u32(b, k + 18 + mid * 6);
            if (Integer.compareUnsigned(needle, straw) < 0) r = mid - 1;
            else if (Integer.compareUnsigned(needle, straw) > 0) l = mid + 1;
            else return s16(b, k + 22 + mid * 6);
        }
        return 0;
    }

    static int coverageIndex(ByteBuffer b, int cov, int glyph) {
        int fmt = u16(b, cov);
        if (fmt == 1) {
            int count = u16(b, cov + 2), l = 0, r = count - 1;
            while (l <= r) {
                int mid = (l + r) >> 1, g = u16(b, cov + 4 + 2 * mid);
                if (glyph < g) r = mid - 1; else if (glyph > g) l = mid + 1; else return mid;
            }
        } else if (fmt == 2) {
            int count = u16(b, cov + 2), l = 0, r = count - 1;
            while (l <= r) {
                int mid = (l + r) >> 1, rec = cov + 4 + 6 * mid;
                int s = u16(b, rec), e = u16(b, rec + 2);
                if (glyph < s) r = mid - 1; else if (glyph > e) l = mid + 1; else return u16(b, rec + 4) + glyph - s;
            }
        }
        return -1;
    }

    static int classDef(ByteBuffer b, int cd, int glyph) {
        int fmt = u16(b, cd);
        if (fmt == 1) {
            int start = u16(b, cd + 2), count = u16(b, cd + 4);
            if (glyph >= start && glyph < start + count) return u16(b, cd + 6 + 2 * (glyph - start));
        } else if (fmt == 2) {
            int count = u16(b, cd + 2), l = 0, r = count - 1;
            while (l <= r) {
                int mid = (l + r) >> 1, rec = cd + 4 + 6 * mid;
                int s = u16(b, rec), e = u16(b, rec + 2);
                if (glyph < s) r = mid - 1; else if (glyph > e) l = mid + 1; else return u16(b, rec + 4);
            }
        }
        return 0;
    }

    static int gposKern(STBTTFontinfo info, int g1, int g2) {
        ByteBuffer b = info.data;
        int g = info.gpos;
        if (g == 0 || u16(b, g) != 1 || u16(b, g + 2) != 0) return 0;
        int lookupList = g + u16(b, g + 8);
        int lookupCount = u16(b, lookupList);
        for (int i = 0; i < lookupCount; i++) {
            int table = lookupList + u16(b, lookupList + 2 + 2 * i);
            int type = u16(b, table), subCount = u16(b, table + 4);
            // Like stb_truetype 1.26: only direct PairPos lookups (type 2). Extension lookups (type 9) are skipped there
            // too, so Inter gets the same (no) kerning as OneClient on the desktop.
            if (type != 2) continue;
            for (int s = 0; s < subCount; s++) {
                int sub = table + u16(b, table + 6 + 2 * s);
                int posFormat = u16(b, sub);
                int cov = coverageIndex(b, sub + u16(b, sub + 2), g1);
                if (cov == -1) continue;
                int vf1 = u16(b, sub + 4), vf2 = u16(b, sub + 6);
                if (vf1 != 4 || vf2 != 0) continue; // only XAdvance on the first glyph, as stb_truetype
                if (posFormat == 1) {
                    int pairSetCount = u16(b, sub + 8);
                    if (cov >= pairSetCount) continue;
                    int set = sub + u16(b, sub + 10 + 2 * cov);
                    int count = u16(b, set), l = 0, r = count - 1;
                    while (l <= r) {
                        int mid = (l + r) >> 1, rec = set + 2 + 4 * mid;
                        int sg = u16(b, rec);
                        if (g2 < sg) r = mid - 1; else if (g2 > sg) l = mid + 1; else return s16(b, rec + 2);
                    }
                } else if (posFormat == 2) {
                    int c1 = classDef(b, sub + u16(b, sub + 8), g1);
                    int c2 = classDef(b, sub + u16(b, sub + 10), g2);
                    int class1Count = u16(b, sub + 12), class2Count = u16(b, sub + 14);
                    if (c1 >= class1Count || c2 >= class2Count) continue;
                    return s16(b, sub + 16 + 2 * (c1 * class2Count + c2));
                }
            }
        }
        return 0;
    }

    public static int stbtt_GetGlyphKernAdvance(STBTTFontinfo info, int g1, int g2) {
        int x = 0;
        if (info.gpos != 0) x += gposKern(info, g1, g2);
        else if (info.kern != 0) x += kernTable(info, g1, g2);
        return x;
    }

    public static int stbtt_GetCodepointKernAdvance(STBTTFontinfo info, int c1, int c2) {
        if (info.kern == 0 && info.gpos == 0) return 0;
        return stbtt_GetGlyphKernAdvance(info, stbtt_FindGlyphIndex(info, c1), stbtt_FindGlyphIndex(info, c2));
    }

    // ---- glyph outlines ----
    static int glyfOffset(STBTTFontinfo info, int glyph) {
        if (info.glyf == 0 || glyph >= info.numGlyphs) return -1;
        int g1, g2;
        if (info.indexToLocFormat == 0) {
            g1 = info.glyf + u16(info.data, info.loca + glyph * 2) * 2;
            g2 = info.glyf + u16(info.data, info.loca + glyph * 2 + 2) * 2;
        } else {
            g1 = info.glyf + u32(info.data, info.loca + glyph * 4);
            g2 = info.glyf + u32(info.data, info.loca + glyph * 4 + 4);
        }
        return g1 == g2 ? -1 : g1;
    }

    /** x0,y0,x1,y1 of the glyph box in font units, or false. */
    static boolean glyphBox(STBTTFontinfo info, int glyph, int[] box) {
        if (info.glyf == 0) return info.cff != 0 && Cff.box(info, glyph, box);
        int g = glyfOffset(info, glyph);
        if (g < 0) return false;
        box[0] = s16(info.data, g + 2); box[1] = s16(info.data, g + 4);
        box[2] = s16(info.data, g + 6); box[3] = s16(info.data, g + 8);
        return true;
    }

    public static boolean stbtt_GetGlyphBox(STBTTFontinfo info, int glyph, int[] x0, int[] y0, int[] x1, int[] y1) {
        int[] box = new int[4];
        if (!glyphBox(info, glyph, box)) return false;
        if (x0 != null) x0[0] = box[0];
        if (y0 != null) y0[0] = box[1];
        if (x1 != null) x1[0] = box[2];
        if (y1 != null) y1[0] = box[3];
        return true;
    }

    /** Vertex list in font units: rows of {type, x, y, cx, cy, cx1, cy1}. */
    static final class Shape {
        int[][] v = new int[64][];
        int n;
        void add(int type, int x, int y, int cx, int cy) {
            if (n == v.length) v = Arrays.copyOf(v, n * 2);
            v[n++] = new int[]{type, x, y, cx, cy, 0, 0};
        }
    }

    static Shape glyphShape(STBTTFontinfo info, int glyph, int depth) {
        if (info.glyf == 0) return info.cff != 0 ? Cff.shape(info, glyph) : new Shape();
        Shape out = new Shape();
        ByteBuffer b = info.data;
        int g = glyfOffset(info, glyph);
        if (g < 0 || depth > 8) return out;
        int numberOfContours = s16(b, g);
        if (numberOfContours > 0) {
            int endPts = g + 10;
            int ins = u16(b, g + 10 + numberOfContours * 2);
            int p = g + 10 + numberOfContours * 2 + 2 + ins;
            int n = 1 + u16(b, endPts + numberOfContours * 2 - 2);
            int[] flags = new int[n], xs = new int[n], ys = new int[n];
            int flagcount = 0, fl = 0;
            for (int i = 0; i < n; i++) {
                if (flagcount == 0) {
                    fl = u8(b, p++);
                    if ((fl & 8) != 0) flagcount = u8(b, p++);
                } else --flagcount;
                flags[i] = fl;
            }
            int x = 0;
            for (int i = 0; i < n; i++) {
                int f = flags[i];
                if ((f & 2) != 0) { int dx = u8(b, p++); x += (f & 16) != 0 ? dx : -dx; }
                else if ((f & 16) == 0) { x += s16(b, p); p += 2; }
                xs[i] = x;
            }
            int y = 0;
            for (int i = 0; i < n; i++) {
                int f = flags[i];
                if ((f & 4) != 0) { int dy = u8(b, p++); y += (f & 32) != 0 ? dy : -dy; }
                else if ((f & 32) == 0) { y += s16(b, p); p += 2; }
                ys[i] = y;
            }
            // stb_truetype's contour walk (handles off-curve start points and implied on-curve midpoints)
            int sx = 0, sy = 0, cx = 0, cy = 0, scx = 0, scy = 0;
            boolean wasOff = false, startOff = false;
            int nextMove = 0, j = 0;
            for (int i = 0; i < n; i++) {
                int f = flags[i];
                int px = xs[i], py = ys[i];
                if (nextMove == i) {
                    if (i != 0) closeShape(out, wasOff, startOff, sx, sy, scx, scy, cx, cy);
                    startOff = (f & 1) == 0;
                    if (startOff) {
                        scx = px; scy = py;
                        if ((flags[i + 1] & 1) == 0) { sx = (px + xs[i + 1]) >> 1; sy = (py + ys[i + 1]) >> 1; }
                        else { sx = xs[i + 1]; sy = ys[i + 1]; ++i; }
                    } else { sx = px; sy = py; }
                    out.add(STBTT_vmove, sx, sy, 0, 0);
                    wasOff = false;
                    nextMove = 1 + u16(b, endPts + j * 2);
                    ++j;
                } else {
                    if ((f & 1) == 0) {
                        if (wasOff) out.add(STBTT_vcurve, (cx + px) >> 1, (cy + py) >> 1, cx, cy);
                        cx = px; cy = py; wasOff = true;
                    } else {
                        if (wasOff) out.add(STBTT_vcurve, px, py, cx, cy);
                        else out.add(STBTT_vline, px, py, 0, 0);
                        wasOff = false;
                    }
                }
            }
            closeShape(out, wasOff, startOff, sx, sy, scx, scy, cx, cy);
        } else if (numberOfContours < 0) {
            int comp = g + 10;
            boolean more = true;
            while (more) {
                int flags = u16(b, comp), gidx = u16(b, comp + 2);
                comp += 4;
                float m0 = 1, m1 = 0, m2 = 0, m3 = 1, m4, m5;
                if ((flags & 2) != 0) {
                    if ((flags & 1) != 0) { m4 = s16(b, comp); m5 = s16(b, comp + 2); comp += 4; }
                    else { m4 = (byte) b.get(comp); m5 = (byte) b.get(comp + 1); comp += 2; }
                } else { m4 = 0; m5 = 0; if ((flags & 1) != 0) comp += 4; else comp += 2; } // point matching unsupported, as stb
                if ((flags & (1 << 3)) != 0) { m0 = m3 = s16(b, comp) / 16384f; comp += 2; }
                else if ((flags & (1 << 6)) != 0) { m0 = s16(b, comp) / 16384f; m3 = s16(b, comp + 2) / 16384f; comp += 4; }
                else if ((flags & (1 << 7)) != 0) {
                    m0 = s16(b, comp) / 16384f; m1 = s16(b, comp + 2) / 16384f; m2 = s16(b, comp + 4) / 16384f; m3 = s16(b, comp + 6) / 16384f; comp += 8;
                }
                float mm = (float) Math.sqrt(m0 * m0 + m1 * m1), nn = (float) Math.sqrt(m2 * m2 + m3 * m3);
                Shape c = glyphShape(info, gidx, depth + 1);
                for (int i = 0; i < c.n; i++) {
                    int[] v = c.v[i];
                    float x = v[1], y = v[2];
                    int vx = (int) (mm * (m0 * x + m2 * y + m4)), vy = (int) (nn * (m1 * x + m3 * y + m5));
                    x = v[3]; y = v[4];
                    int vcx = (int) (mm * (m0 * x + m2 * y + m4)), vcy = (int) (nn * (m1 * x + m3 * y + m5));
                    out.add(v[0], vx, vy, vcx, vcy);
                }
                more = (flags & (1 << 5)) != 0;
            }
        }
        return out;
    }

    static void closeShape(Shape out, boolean wasOff, boolean startOff, int sx, int sy, int scx, int scy, int cx, int cy) {
        if (startOff) {
            if (wasOff) out.add(STBTT_vcurve, (cx + scx) >> 1, (cy + scy) >> 1, cx, cy);
            out.add(STBTT_vcurve, sx, sy, scx, scy);
        } else {
            if (wasOff) out.add(STBTT_vcurve, sx, sy, cx, cy);
            else out.add(STBTT_vline, sx, sy, 0, 0);
        }
    }

    public static STBTTVertex.Buffer stbtt_GetGlyphShape(STBTTFontinfo info, int glyph) {
        Shape s = glyphShape(info, glyph, 0);
        if (s.n == 0) return null;
        STBTTVertex.Buffer buf = STBTTVertex.calloc(s.n);
        for (int i = 0; i < s.n; i++) {
            int[] v = s.v[i];
            buf.set(i, v[0], v[1], v[2], v[3], v[4], v[5], v[6]);
        }
        return buf;
    }

    public static STBTTVertex.Buffer stbtt_GetCodepointShape(STBTTFontinfo info, int cp) { return stbtt_GetGlyphShape(info, stbtt_FindGlyphIndex(info, cp)); }

    public static void stbtt_FreeShape(STBTTFontinfo info, STBTTVertex.Buffer vertices) {}

    // ---- bitmap boxes ----
    public static void stbtt_GetGlyphBitmapBoxSubpixel(STBTTFontinfo info, int glyph, float scaleX, float scaleY, float shiftX, float shiftY,
                                                       int[] ix0, int[] iy0, int[] ix1, int[] iy1) {
        int[] box = new int[4];
        int a, bb, c, d;
        if (!glyphBox(info, glyph, box)) { a = bb = c = d = 0; }
        else {
            a = (int) Math.floor(box[0] * scaleX + shiftX);
            bb = (int) Math.floor(-box[3] * scaleY + shiftY);
            c = (int) Math.ceil(box[2] * scaleX + shiftX);
            d = (int) Math.ceil(-box[1] * scaleY + shiftY);
        }
        if (ix0 != null) ix0[0] = a;
        if (iy0 != null) iy0[0] = bb;
        if (ix1 != null) ix1[0] = c;
        if (iy1 != null) iy1[0] = d;
    }

    public static void stbtt_GetGlyphBitmapBox(STBTTFontinfo info, int glyph, float sx, float sy, int[] ix0, int[] iy0, int[] ix1, int[] iy1) {
        stbtt_GetGlyphBitmapBoxSubpixel(info, glyph, sx, sy, 0, 0, ix0, iy0, ix1, iy1);
    }

    // ---- rasterizer ----
    /** Flattens a vertex list into line segments (x0,y0,x1,y1 in pixels, y down) appended to {@code seg}. */
    static float[] flatten(int[][] v, int n, float scaleX, float scaleY, float shiftX, float shiftY, float flatness, boolean invert) {
        float objFlat = flatness / Math.min(Math.abs(scaleX), Math.abs(scaleY));
        float tol = objFlat * objFlat;
        float[] seg = new float[256];
        int sn = 0;
        float ys = invert ? -scaleY : scaleY;
        float x = 0, y = 0, startX = 0, startY = 0;
        boolean open = false;
        for (int i = 0; i < n; i++) {
            int[] p = v[i];
            int type = p[0];
            if (type == STBT_MOVE) {
                if (open && (x != startX || y != startY)) { seg = put(seg, sn, x, y, startX, startY, scaleX, ys, shiftX, shiftY); sn += 4; }
                x = startX = p[1]; y = startY = p[2]; open = true;
            } else if (type == STBTT_vline) {
                seg = put(seg, sn, x, y, p[1], p[2], scaleX, ys, shiftX, shiftY); sn += 4;
                x = p[1]; y = p[2];
            } else if (type == STBTT_vcurve) {
                float[][] pts = new float[1][];
                int[] cnt = {0};
                float[] acc = new float[64];
                acc = tessQuad(acc, cnt, x, y, p[3], p[4], p[1], p[2], tol, 0);
                float lx = x, ly = y;
                for (int k = 0; k < cnt[0]; k += 2) { seg = put(seg, sn, lx, ly, acc[k], acc[k + 1], scaleX, ys, shiftX, shiftY); sn += 4; lx = acc[k]; ly = acc[k + 1]; }
                x = p[1]; y = p[2];
            } else if (type == STBTT_vcubic) {
                int[] cnt = {0};
                float[] acc = new float[64];
                acc = tessCubic(acc, cnt, x, y, p[3], p[4], p[5], p[6], p[1], p[2], tol, 0);
                float lx = x, ly = y;
                for (int k = 0; k < cnt[0]; k += 2) { seg = put(seg, sn, lx, ly, acc[k], acc[k + 1], scaleX, ys, shiftX, shiftY); sn += 4; lx = acc[k]; ly = acc[k + 1]; }
                x = p[1]; y = p[2];
            }
        }
        if (open && (x != startX || y != startY)) { seg = put(seg, sn, x, y, startX, startY, scaleX, ys, shiftX, shiftY); sn += 4; }
        return Arrays.copyOf(seg, sn);
    }
    static final int STBT_MOVE = STBTT_vmove;

    static float[] put(float[] seg, int sn, float x0, float y0, float x1, float y1, float sx, float sy, float shx, float shy) {
        if (sn + 4 > seg.length) seg = Arrays.copyOf(seg, seg.length * 2);
        seg[sn] = x0 * sx + shx; seg[sn + 1] = y0 * sy + shy; seg[sn + 2] = x1 * sx + shx; seg[sn + 3] = y1 * sy + shy;
        return seg;
    }

    static float[] addPt(float[] acc, int[] cnt, float x, float y) {
        if (cnt[0] + 2 > acc.length) acc = Arrays.copyOf(acc, acc.length * 2);
        acc[cnt[0]++] = x; acc[cnt[0]++] = y;
        return acc;
    }

    static float[] tessQuad(float[] acc, int[] cnt, float x0, float y0, float x1, float y1, float x2, float y2, float tol, int depth) {
        float mx = (x0 + 2 * x1 + x2) / 4, my = (y0 + 2 * y1 + y2) / 4;
        float dx = (x0 + x2) / 2 - mx, dy = (y0 + y2) / 2 - my;
        if (depth > 16) return acc;
        if (dx * dx + dy * dy > tol) {
            acc = tessQuad(acc, cnt, x0, y0, (x0 + x1) / 2f, (y0 + y1) / 2f, mx, my, tol, depth + 1);
            acc = tessQuad(acc, cnt, mx, my, (x1 + x2) / 2f, (y1 + y2) / 2f, x2, y2, tol, depth + 1);
            return acc;
        }
        return addPt(acc, cnt, x2, y2);
    }

    static float[] tessCubic(float[] acc, int[] cnt, float x0, float y0, float x1, float y1, float x2, float y2, float x3, float y3, float tol, int depth) {
        float dx0 = x1 - x0, dy0 = y1 - y0, dx1 = x2 - x1, dy1 = y2 - y1, dx2 = x3 - x2, dy2 = y3 - y2, dx = x3 - x0, dy = y3 - y0;
        float longlen = (float) (Math.sqrt(dx0 * dx0 + dy0 * dy0) + Math.sqrt(dx1 * dx1 + dy1 * dy1) + Math.sqrt(dx2 * dx2 + dy2 * dy2));
        float shortlen = (float) Math.sqrt(dx * dx + dy * dy);
        float flat2 = longlen * longlen - shortlen * shortlen;
        if (depth > 16) return acc;
        if (flat2 > tol) {
            float x01 = (x0 + x1) / 2, y01 = (y0 + y1) / 2, x12 = (x1 + x2) / 2, y12 = (y1 + y2) / 2, x23 = (x2 + x3) / 2, y23 = (y2 + y3) / 2;
            float xa = (x01 + x12) / 2, ya = (y01 + y12) / 2, xb = (x12 + x23) / 2, yb = (y12 + y23) / 2, mx = (xa + xb) / 2, my = (ya + yb) / 2;
            acc = tessCubic(acc, cnt, x0, y0, x01, y01, xa, ya, mx, my, tol, depth + 1);
            acc = tessCubic(acc, cnt, mx, my, xb, yb, x23, y23, x3, y3, tol, depth + 1);
            return acc;
        }
        return addPt(acc, cnt, x3, y3);
    }

    /**
     * Exact-area coverage rasterizer (signed area accumulation, non-zero-ish via absolute accumulated coverage, like
     * stb_truetype's v2 rasterizer for well-formed outlines). Segments are in pixel space relative to (offX, offY).
     */
    static void rasterSegments(float[] seg, int w, int h, int offX, int offY, ByteBuffer out, int stride) {
        if (w <= 0 || h <= 0) return;
        // font-rs accumulation: one running sum over the whole buffer (a row's spill at x == w lands on the next
        // row's start and cancels there). x is clamped to [0, w] so geometry left of the bitmap still covers the row.
        float[] acc = new float[w * h + 4];
        for (int s = 0; s < seg.length; s += 4) {
            float x0 = Math.max(0, Math.min(w, seg[s] - offX)), x1 = Math.max(0, Math.min(w, seg[s + 2] - offX));
            line(acc, w, h, x0, seg[s + 1] - offY, x1, seg[s + 3] - offY);
        }
        float a = 0;
        int base = out.position();
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                a += acc[y * w + x];
                float c = Math.min(1f, Math.abs(a));
                out.put(base + y * stride + x, (byte) (int) (c * 255f + 0.5f));
            }
        }
    }

    static void add(float[] acc, int i, float v) { if (i >= 0 && i < acc.length) acc[i] += v; }

    /** Port of font-rs Raster::draw_line (signed area into a w*h accumulation buffer). */
    static void line(float[] acc, int w, int h, float px0, float py0, float px1, float py1) {
        if (Math.abs(py0 - py1) <= 1e-6f) return;
        float dir, x0p, y0p, x1p, y1p;
        if (py0 < py1) { dir = 1; x0p = px0; y0p = py0; x1p = px1; y1p = py1; }
        else { dir = -1; x0p = px1; y0p = py1; x1p = px0; y1p = py0; }
        float dxdy = (x1p - x0p) / (y1p - y0p);
        float x = x0p;
        int ys = (int) Math.max(0, y0p);
        if (y0p < 0) x -= y0p * dxdy;
        int ye = Math.min(h, (int) Math.ceil(y1p));
        for (int y = ys; y < ye; y++) {
            int row = y * w;
            float dy = Math.min(y + 1f, y1p) - Math.max((float) y, y0p);
            float xnext = x + dxdy * dy;
            float d = dy * dir;
            float xa = Math.min(x, xnext), xb = Math.max(x, xnext);
            float xaf = (float) Math.floor(xa);
            int x0i = (int) xaf;
            int x1i = (int) Math.ceil(xb);
            if (x1i <= x0i + 1) {
                float xmf = 0.5f * (x + xnext) - xaf;
                add(acc, row + x0i, d - d * xmf);
                add(acc, row + x0i + 1, d * xmf);
            } else {
                float s = 1f / (xb - xa);
                float x0f = xa - xaf;
                float a0 = 0.5f * s * (1 - x0f) * (1 - x0f);
                float x1f = xb - (float) Math.ceil(xb) + 1;
                float am = 0.5f * s * x1f * x1f;
                add(acc, row + x0i, d * a0);
                if (x1i == x0i + 2) add(acc, row + x0i + 1, d * (1 - a0 - am));
                else {
                    float a1 = s * (1.5f - x0f);
                    add(acc, row + x0i + 1, d * (a1 - a0));
                    for (int xi = x0i + 2; xi < x1i - 1; xi++) add(acc, row + xi, d * s);
                    float a2 = a1 + (x1i - x0i - 3) * s;
                    add(acc, row + x1i - 1, d * (1 - a2 - am));
                }
                add(acc, row + x1i, d * am);
            }
            x = xnext;
        }
    }

    static int[][] verts(STBTTVertex.Buffer vb) {
        int n = vb.remaining();
        int[][] v = new int[n][];
        for (int i = 0; i < n; i++) {
            STBTTVertex t = vb.vertexAt(vb.position + i);
            v[i] = new int[]{t.type(), t.x(), t.y(), t.cx(), t.cy(), t.cx1(), t.cy1()};
        }
        return v;
    }

    public static void stbtt_Rasterize(STBTTBitmap result, float flatness, STBTTVertex.Buffer vertices, float scaleX, float scaleY,
                                       float shiftX, float shiftY, int xOff, int yOff, boolean invert) {
        if (vertices == null || result == null || result.pixels == null) return;
        int[][] v = verts(vertices);
        float[] seg = flatten(v, v.length, scaleX, scaleY, shiftX, shiftY, flatness, invert);
        rasterSegments(seg, result.w, result.h, xOff, yOff, result.pixels, result.stride);
    }

    public static void stbtt_MakeGlyphBitmapSubpixel(STBTTFontinfo info, ByteBuffer output, int outW, int outH, int outStride,
                                                     float scaleX, float scaleY, float shiftX, float shiftY, int glyph) {
        int[] ix0 = new int[1], iy0 = new int[1];
        stbtt_GetGlyphBitmapBoxSubpixel(info, glyph, scaleX, scaleY, shiftX, shiftY, ix0, iy0, null, null);
        for (int y = 0; y < outH; y++) for (int x = 0; x < outW; x++) output.put(output.position() + y * outStride + x, (byte) 0);
        Shape s = glyphShape(info, glyph, 0);
        if (s.n == 0 || outW <= 0 || outH <= 0) return;
        float[] seg = flatten(s.v, s.n, scaleX, scaleY, shiftX, shiftY, 0.35f, true);
        rasterSegments(seg, outW, outH, ix0[0], iy0[0], output, outStride);
    }

    public static void stbtt_MakeGlyphBitmap(STBTTFontinfo info, ByteBuffer output, int w, int h, int stride, float sx, float sy, int glyph) {
        stbtt_MakeGlyphBitmapSubpixel(info, output, w, h, stride, sx, sy, 0, 0, glyph);
    }

    // ---- signed distance field ----
    public static ByteBuffer stbtt_GetGlyphSDF(STBTTFontinfo info, float scale, int glyph, int padding, byte onedgeValue, float pixelDistScale,
                                               int[] width, int[] height, int[] xoff, int[] yoff) {
        // Port of stb_truetype 1.26-1.28 stbtt_GetGlyphSDF, on the unflattened outline like stb (lines and quadratic
        // curves; stb skips STBTT_vcubic vertices in both the distance and the winding, so CFF/.otf curves are skipped
        // here too, which is what the desktop's native stb gives). Every float operation is stb's, in stb's order, so
        // the bytes match native stb (checked against LWJGL 3.4.3 lwjgl_stb.dll: handover\FRZ1-msdf-glyph-sdf).
        // Two speed-ups that cannot change a result:
        //  - the winding (stbtt__compute_crossings_x) is split into its per-row part (the ray's y is the same for the
        //    whole row) and a per-pixel compare, with the same float expressions;
        //  - a vertex whose box is farther than the running min_dist is skipped: none of its candidates could have
        //    lowered min_dist (the margin covers float error), and vertices are still visited in stb's order.
        if (scale == 0) return null;
        float scaleX = scale, scaleY = scale;
        int[] b0 = new int[1], b1 = new int[1], b2 = new int[1], b3 = new int[1];
        stbtt_GetGlyphBitmapBoxSubpixel(info, glyph, scale, scale, 0f, 0f, b0, b1, b2, b3);
        int ix0 = b0[0], iy0 = b1[0], ix1 = b2[0], iy1 = b3[0];
        if (ix0 == ix1 || iy0 == iy1) {
            if (width != null) width[0] = 0;
            if (height != null) height[0] = 0;
            if (xoff != null) xoff[0] = 0;
            if (yoff != null) yoff[0] = 0;
            return null;
        }
        ix0 -= padding; iy0 -= padding; ix1 += padding; iy1 += padding;
        int w = ix1 - ix0, h = iy1 - iy0;
        if (width != null) width[0] = w;
        if (height != null) height[0] = h;
        if (xoff != null) xoff[0] = ix0;
        if (yoff != null) yoff[0] = iy0;
        long t0 = System.nanoTime();
        byte[] pix = SdfCache.get(info, scale, glyph, padding, onedgeValue, pixelDistScale, ix0, iy0, w, h);
        boolean hit = pix != null;
        if (!hit) {
            pix = sdfPixels(info, scale, glyph, onedgeValue, pixelDistScale, ix0, iy0, ix1, iy1);
            SdfCache.put(info, scale, glyph, padding, onedgeValue, pixelDistScale, ix0, iy0, w, h, pix);
        }
        SdfCache.count(hit, w * h, System.nanoTime() - t0);
        ByteBuffer out = MemoryUtil.memAlloc(w * h);
        out.put(pix);
        out.position(0);
        return out;
    }

    /** The field itself (stb's per-pixel loop) for the padded box ix0..ix1 x iy0..iy1. */
    static byte[] sdfPixels(STBTTFontinfo info, float scale, int glyph, byte onedgeValue, float pixelDistScale, int ix0, int iy0, int ix1, int iy1) {
        int w = ix1 - ix0, h = iy1 - iy0;
        float scaleX = scale, scaleY = -scale;

        final float eps = (float) (1. / 1024), eps2 = eps * eps;
        Shape s = glyphShape(info, glyph, 0);
        int n = s.n;
        int[] type = new int[n], vx = new int[n], vy = new int[n], vcx = new int[n], vcy = new int[n];
        for (int i = 0; i < n; i++) {
            int[] v = s.v[i];
            // stbtt_vertex stores short coordinates
            type[i] = v[0]; vx[i] = (short) v[1]; vy[i] = (short) v[2]; vcx[i] = (short) v[3]; vcy[i] = (short) v[4];
        }
        float[] pre = new float[n];
        float[] px0 = new float[n], py0 = new float[n], px1 = new float[n], py1 = new float[n], pcx = new float[n], pcy = new float[n];
        float[] bbx0 = new float[n], bby0 = new float[n], bbx1 = new float[n], bby1 = new float[n];
        int[] dl = new int[n]; // vertices the distance loop reads, in stb's order
        int nd = 0;
        for (int i = 0, j = n - 1; i < n; j = i++) {
            if (type[i] == STBTT_vline) {
                float x0 = vx[i] * scaleX, y0 = vy[i] * scaleY;
                float x1 = vx[j] * scaleX, y1 = vy[j] * scaleY;
                float d = (float) Math.sqrt((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0));
                pre[i] = (d < eps) ? 0.0f : 1.0f / d;
            } else if (type[i] == STBTT_vcurve) {
                float x2 = vx[j] * scaleX, y2 = vy[j] * scaleY;
                float x1 = vcx[i] * scaleX, y1 = vcy[i] * scaleY;
                float x0 = vx[i] * scaleX, y0 = vy[i] * scaleY;
                float bx = x0 - 2 * x1 + x2, by = y0 - 2 * y1 + y2;
                float len2 = bx * bx + by * by;
                pre[i] = len2 >= eps2 ? 1.0f / len2 : 0.0f;
            } else pre[i] = 0.0f;
            // the distance loop reads verts[i-1] (i > 0 for any line or curve: a shape starts with a move)
            if (i > 0 && ((type[i] == STBTT_vline && pre[i] != 0.0f) || type[i] == STBTT_vcurve)) {
                dl[nd++] = i;
                px0[i] = vx[i] * scaleX; py0[i] = vy[i] * scaleY;
                px1[i] = vx[i - 1] * scaleX; py1[i] = vy[i - 1] * scaleY;
                pcx[i] = vcx[i] * scaleX; pcy[i] = vcy[i] * scaleY;
                float ax = Math.min(px0[i], px1[i]), ay = Math.min(py0[i], py1[i]), bx = Math.max(px0[i], px1[i]), by = Math.max(py0[i], py1[i]);
                if (type[i] == STBTT_vcurve) { ax = Math.min(ax, pcx[i]); ay = Math.min(ay, pcy[i]); bx = Math.max(bx, pcx[i]); by = Math.max(by, pcy[i]); }
                bbx0[i] = ax; bby0[i] = ay; bbx1[i] = bx; bby1[i] = by;
            }
        }
        // per-row crossing list: a crossing adds dir when x > minX && hit(x) < 0, hit(x) = ((hx0 - x) + hp) + hq for
        // curve hits and x_inter < x for line hits (kind 0)
        int cap = 2 * n + 2;
        int[] cKind = new int[cap], cDir = new int[cap];
        float[] cMin = new float[cap], cA = new float[cap], cP = new float[cap], cQ = new float[cap];

        int onedge = onedgeValue & 0xFF;
        // the field is built in a Java array and copied into the native buffer once: a per-byte put on a direct buffer is a
        // native memory call each time in the browser JVM (2 million of them for walksy's start-up set)
        byte[] pix = new byte[w * h];
        for (int y = iy0; y < iy1; ++y) {
            float sy = (float) y + 0.5f;
            float yg = sy / scaleY;
            // stbtt__compute_crossings_x, row part
            float ry = yg;
            float yFrac = (float) (ry % 1.0);
            if (yFrac < 0.01f) ry += 0.01f;
            else if (yFrac > 0.99f) ry -= 0.01f;
            int nc = 0;
            for (int i = 0; i < n; ++i) {
                if (type[i] == STBTT_vline) {
                    int x0 = vx[i - 1], y0 = vy[i - 1], x1 = vx[i], y1 = vy[i];
                    if (ry > Math.min(y0, y1) && ry < Math.max(y0, y1)) {
                        cKind[nc] = 0; cMin[nc] = Math.min(x0, x1);
                        cA[nc] = (ry - y0) / (y1 - y0) * (x1 - x0) + x0;
                        cDir[nc++] = (y0 < y1) ? 1 : -1;
                    }
                }
                if (type[i] == STBTT_vcurve) {
                    int x0 = vx[i - 1], y0 = vy[i - 1], x1 = vcx[i], y1 = vcy[i], x2 = vx[i], y2 = vy[i];
                    int ax = Math.min(x0, Math.min(x1, x2)), ay = Math.min(y0, Math.min(y1, y2));
                    int by = Math.max(y0, Math.max(y1, y2));
                    if (ry > ay && ry < by) {
                        if ((x0 == x1 && y0 == y1) || (x1 == x2 && y1 == y2)) {
                            x0 = vx[i - 1]; y0 = vy[i - 1]; x1 = vx[i]; y1 = vy[i];
                            if (ry > Math.min(y0, y1) && ry < Math.max(y0, y1)) {
                                // both "x > ax" and "x > min(x0, x1)" hold for this branch in stb
                                cKind[nc] = 0; cMin[nc] = Math.max(ax, Math.min(x0, x1));
                                cA[nc] = (ry - y0) / (y1 - y0) * (x1 - x0) + x0;
                                cDir[nc++] = (y0 < y1) ? 1 : -1;
                            }
                        } else {
                            nc = rowBezier(ry, x0, y0, x1, y1, x2, y2, ax, cKind, cDir, cMin, cA, cP, cQ, nc);
                        }
                    }
                }
            }
            int row = (y - iy0) * w;
            for (int x = ix0; x < ix1; ++x) {
                float sx = (float) x + 0.5f;
                float xg = sx / scaleX;
                int winding = 0;
                for (int c = 0; c < nc; c++) {
                    if (!(xg > cMin[c])) continue;
                    if (cKind[c] == 0) { if (cA[c] < xg) winding += cDir[c]; }
                    else if (((cA[c] - xg) + cP[c]) + cQ[c] < 0) winding += cDir[c];
                }
                float minDist = 999999.0f;
                for (int k = 0; k < nd; ++k) {
                    int i = dl[k];
                    // exact skip: every candidate of vertex i lies in its box, so is at least this far away
                    float m = minDist * 1.0001f + 0.001f;
                    if (sx < bbx0[i] - m || sx > bbx1[i] + m || sy < bby0[i] - m || sy > bby1[i] + m) continue;
                    float x0 = px0[i], y0 = py0[i];
                    if (type[i] == STBTT_vline) {
                        float x1 = px1[i], y1 = py1[i];
                        float d, d2 = (x0 - sx) * (x0 - sx) + (y0 - sy) * (y0 - sy);
                        if (d2 < minDist * minDist) minDist = (float) Math.sqrt(d2);
                        d = (float) Math.abs((x1 - x0) * (y0 - sy) - (y1 - y0) * (x0 - sx)) * pre[i];
                        if (d < minDist) {
                            float dx = x1 - x0, dy = y1 - y0;
                            float qx = x0 - sx, qy = y0 - sy;
                            float t = -(qx * dx + qy * dy) / (dx * dx + dy * dy);
                            if (t >= 0.0f && t <= 1.0f) minDist = d;
                        }
                    } else {
                        float x2 = px1[i], y2 = py1[i];
                        float x1 = pcx[i], y1 = pcy[i];
                        if (sx > bbx0[i] - minDist && sx < bbx1[i] + minDist && sy > bby0[i] - minDist && sy < bby1[i] + minDist) {
                            minDist = curveDist(sx, sy, x0, y0, x1, y1, x2, y2, pre[i], eps2, minDist);
                        }
                    }
                }
                if (winding == 0) minDist = -minDist;
                float val = onedge + pixelDistScale * minDist;
                if (val < 0) val = 0;
                else if (val > 255) val = 255;
                pix[row + (x - ix0)] = (byte) (int) val;
            }
        }
        return pix;
    }

    /** stbtt__ray_intersect_bezier for the ray (x, ry) + t*(1, 0), split into the row part (kept) and x. */
    static int rowBezier(float ry, int ix0, int iy0, int ix1, int iy1, int ix2, int iy2, int ax, int[] kind, int[] dir, float[] min,
                         float[] ca, float[] cp, float[] cq, int nc) {
        float q00 = ix0, q01 = iy0, q10 = ix1, q11 = iy1, q20 = ix2, q21 = iy2;
        // ray = (1, 0): q*perp = q[1]*1 - q[0]*0, roperp = ry*1 - x*0; the x*0 / y*0 terms are +-0 and drop out exactly
        float q0perp = q01 * 1 - q00 * 0, q1perp = q11 * 1 - q10 * 0, q2perp = q21 * 1 - q20 * 0, roperp = ry * 1;
        float a = q0perp - 2 * q1perp + q2perp;
        float b = q1perp - q0perp;
        float c = q0perp - roperp;
        float s0 = 0f, s1 = 0f;
        int numS = 0;
        if (a != 0.0) {
            float discr = b * b - a * c;
            if (discr > 0.0) {
                float rcpna = -1 / a;
                float d = (float) Math.sqrt(discr);
                s0 = (b + d) * rcpna;
                s1 = (b - d) * rcpna;
                if (s0 >= 0.0 && s0 <= 1.0) numS = 1;
                if (d > 0.0 && s1 >= 0.0 && s1 <= 1.0) {
                    if (numS == 0) s0 = s1;
                    ++numS;
                }
            }
        } else {
            s0 = c / (-2 * b);
            if (s0 >= 0.0 && s0 <= 1.0) numS = 1;
        }
        if (numS == 0) return nc;
        // rcp_len2 = 1, rayn = (1, 0): q*d = q[0], rod = x
        float q0d = q00, q1d = q10, q2d = q20;
        float q10d = q1d - q0d, q20d = q2d - q0d;
        kind[nc] = 1; min[nc] = ax; ca[nc] = q0d;
        cp[nc] = s0 * (2.0f - 2.0f * s0) * q10d; cq[nc] = s0 * s0 * q20d;
        dir[nc++] = (a * s0 + b) < 0 ? -1 : 1;
        if (numS > 1) {
            kind[nc] = 1; min[nc] = ax; ca[nc] = q0d;
            cp[nc] = s1 * (2.0f - 2.0f * s1) * q10d; cq[nc] = s1 * s1 * q20d;
            dir[nc++] = (a * s1 + b) < 0 ? -1 : 1;
        }
        return nc;
    }

    /** The STBTT_vcurve branch of stbtt_GetGlyphSDF's distance loop, after its box test. */
    static float curveDist(float sx, float sy, float x0, float y0, float x1, float y1, float x2, float y2, float aInv, float eps2, float minDist) {
        int num = 0;
        float ax = x1 - x0, ay = y1 - y0;
        float bx = x0 - 2 * x1 + x2, by = y0 - 2 * y1 + y2;
        float mx = x0 - sx, my = y0 - sy;
        float[] res = {0f, 0f, 0f};
        if (aInv == 0.0) {
            float a = 3 * (ax * bx + ay * by);
            float b = 2 * (ax * ax + ay * ay) + (mx * bx + my * by);
            float c = mx * ax + my * ay;
            if (Math.abs(a) < eps2) {
                if (Math.abs(b) >= eps2) res[num++] = -c / b;
            } else {
                float discriminant = b * b - 4 * a * c;
                if (discriminant < 0) num = 0;
                else {
                    float root = (float) Math.sqrt(discriminant);
                    res[0] = (-b - root) / (2 * a);
                    res[1] = (-b + root) / (2 * a);
                    num = 2;
                }
            }
        } else {
            float b = 3 * (ax * bx + ay * by) * aInv;
            float c = (2 * (ax * ax + ay * ay) + (mx * bx + my * by)) * aInv;
            float d = (mx * ax + my * ay) * aInv;
            num = solveCubic(b, c, d, res);
        }
        float dist2 = (x0 - sx) * (x0 - sx) + (y0 - sy) * (y0 - sy);
        if (dist2 < minDist * minDist) minDist = (float) Math.sqrt(dist2);
        for (int k = 0; k < 3; k++) {
            if (num >= k + 1 && res[k] >= 0.0f && res[k] <= 1.0f) {
                float t = res[k], it = 1.0f - t;
                float px = it * it * x0 + 2 * t * it * x1 + t * t * x2;
                float py = it * it * y0 + 2 * t * it * y1 + t * t * y2;
                dist2 = (px - sx) * (px - sx) + (py - sy) * (py - sy);
                if (dist2 < minDist * minDist) minDist = (float) Math.sqrt(dist2);
            }
        }
        return minDist;
    }

    static float cuberoot(float x) {
        if (x < 0) return -(float) Math.pow(-x, 1.0f / 3.0f);
        else return (float) Math.pow(x, 1.0f / 3.0f);
    }

    /** stbtt__solve_cubic: x^3 + a*x^2 + b*x + c = 0. */
    static int solveCubic(float a, float b, float c, float[] r) {
        float s = -a / 3;
        float p = b - a * a / 3;
        float q = a * (2 * a * a - 9 * b) / 27 + c;
        float p3 = p * p * p;
        float d = q * q + 4 * p3 / 27;
        if (d >= 0) {
            float z = (float) Math.sqrt(d);
            float u = (-q + z) / 2;
            float v = (-q - z) / 2;
            u = cuberoot(u);
            v = cuberoot(v);
            r[0] = s + u + v;
            return 1;
        } else {
            float u = (float) Math.sqrt(-p / 3);
            float v = (float) Math.acos(-Math.sqrt(-27 / p3) * q / 2) / 3;
            float m = (float) Math.cos(v);
            float nn = (float) Math.cos(v - 3.141592 / 2) * 1.732050808f;
            r[0] = s + u * 2 * m;
            r[1] = s - u * (m + nn);
            r[2] = s - u * (m - nn);
            return 3;
        }
    }

    // ---- LWJGL IntBuffer / default-offset overloads (WalksyLib). Like LWJGL, each result goes to buf.position()
    // without moving it, and a null buffer is skipped. ----
    static int[] one(java.nio.IntBuffer b) { return b == null ? null : new int[1]; }
    static void put(java.nio.IntBuffer b, int[] v) { if (b != null) b.put(b.position(), v[0]); }

    public static boolean stbtt_InitFont(STBTTFontinfo info, ByteBuffer data) {
        return stbtt_InitFont(info, data, 0);
    }

    public static void stbtt_GetFontVMetrics(STBTTFontinfo info, java.nio.IntBuffer ascent, java.nio.IntBuffer descent, java.nio.IntBuffer lineGap) {
        int[] a = one(ascent), d = one(descent), g = one(lineGap);
        stbtt_GetFontVMetrics(info, a, d, g);
        put(ascent, a); put(descent, d); put(lineGap, g);
    }

    public static void stbtt_GetCodepointHMetrics(STBTTFontinfo info, int cp, java.nio.IntBuffer advance, java.nio.IntBuffer lsb) {
        int[] a = one(advance), l = one(lsb);
        stbtt_GetCodepointHMetrics(info, cp, a, l);
        put(advance, a); put(lsb, l);
    }

    /** stb_truetype stbtt_GetGlyphBitmapSubpixel with shift 0: bitmap box, a w*h buffer (freed by stbtt_FreeBitmap), null when empty. */
    public static ByteBuffer stbtt_GetCodepointBitmap(STBTTFontinfo info, float scaleX, float scaleY, int cp,
                                                      java.nio.IntBuffer width, java.nio.IntBuffer height, java.nio.IntBuffer xoff, java.nio.IntBuffer yoff) {
        int glyph = stbtt_FindGlyphIndex(info, cp);
        if (scaleX == 0) scaleX = scaleY;
        if (scaleY == 0) { if (scaleX == 0) return null; scaleY = scaleX; }
        int[] x0 = new int[1], y0 = new int[1], x1 = new int[1], y1 = new int[1];
        stbtt_GetGlyphBitmapBoxSubpixel(info, glyph, scaleX, scaleY, 0, 0, x0, y0, x1, y1);
        int w = x1[0] - x0[0], h = y1[0] - y0[0];
        ByteBuffer out = null;
        if (w > 0 && h > 0) {
            out = MemoryUtil.memAlloc(w * h);
            stbtt_MakeGlyphBitmapSubpixel(info, out, w, h, w, scaleX, scaleY, 0, 0, glyph);
        } else { w = 0; h = 0; }
        put(width, new int[]{w}); put(height, new int[]{h}); put(xoff, x0); put(yoff, y0);
        return out;
    }

    public static ByteBuffer stbtt_GetCodepointSDF(STBTTFontinfo info, float scale, int cp, int padding, byte onedgeValue, float pixelDistScale,
                                                   java.nio.IntBuffer width, java.nio.IntBuffer height, java.nio.IntBuffer xoff, java.nio.IntBuffer yoff) {
        int[] w = one(width), h = one(height), x = one(xoff), y = one(yoff);
        ByteBuffer out = stbtt_GetGlyphSDF(info, scale, stbtt_FindGlyphIndex(info, cp), padding, onedgeValue, pixelDistScale, w, h, x, y);
        if (out != null) { put(width, w); put(height, h); put(xoff, x); put(yoff, y); }
        return out;
    }

    public static void stbtt_FreeSDF(ByteBuffer bitmap) {
        if (bitmap != null) MemoryUtil.memFree(bitmap);
    }

    public static void stbtt_FreeBitmap(ByteBuffer bitmap) {
        if (bitmap != null) MemoryUtil.memFree(bitmap);
    }
}
