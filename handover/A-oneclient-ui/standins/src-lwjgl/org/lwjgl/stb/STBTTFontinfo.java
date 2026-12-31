package org.lwjgl.stb;

import java.nio.ByteBuffer;

/** Webcraft stand-in for LWJGL's stbtt_fontinfo: table offsets filled by STBTruetype.stbtt_InitFont. */
public class STBTTFontinfo {
    ByteBuffer data;
    int fontstart, numGlyphs;
    int loca, head, glyf, hhea, hmtx, kern, gpos, cff;
    int indexMap, indexToLocFormat;

    public static STBTTFontinfo malloc() { return new STBTTFontinfo(); }
    public static STBTTFontinfo calloc() { return new STBTTFontinfo(); }
    public static STBTTFontinfo create() { return new STBTTFontinfo(); }
    public void free() { data = null; }
    public void close() { free(); }
    public int numGlyphs() { return numGlyphs; }
}
