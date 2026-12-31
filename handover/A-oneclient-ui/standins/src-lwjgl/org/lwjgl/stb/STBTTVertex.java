package org.lwjgl.stb;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import org.lwjgl.system.MemoryUtil;

/**
 * Webcraft stand-in for LWJGL's stbtt_vertex struct (same field offsets, 14 bytes). Storage is a ByteBuffer from
 * Webcraft's MemoryUtil.memAlloc, so address() + offset works with MemoryUtil.memPutShort/memPutByte the way
 * PolyCompose's StbFonts writes vertices before stbtt_Rasterize.
 */
public class STBTTVertex {
    public static final int SIZEOF = 14, ALIGNOF = 2;
    public static final int X = 0, Y = 2, CX = 4, CY = 6, CX1 = 8, CY1 = 10, TYPE = 12;

    final ByteBuffer mem;
    final int off;

    STBTTVertex(ByteBuffer mem, int off) { this.mem = mem; this.off = off; }

    public long address() { return MemoryUtil.memAddress(mem) + off; }
    public short x() { return mem.getShort(off + X); }
    public short y() { return mem.getShort(off + Y); }
    public short cx() { return mem.getShort(off + CX); }
    public short cy() { return mem.getShort(off + CY); }
    public short cx1() { return mem.getShort(off + CX1); }
    public short cy1() { return mem.getShort(off + CY1); }
    public byte type() { return mem.get(off + TYPE); }
    public int sizeof() { return SIZEOF; }
    public void free() {}
    public void close() {}

    static ByteBuffer alloc(int count) {
        ByteBuffer b = MemoryUtil.memAlloc(Math.max(1, count) * SIZEOF).order(ByteOrder.LITTLE_ENDIAN);
        for (int i = 0; i < b.capacity(); i++) b.put(i, (byte) 0);
        return b;
    }

    public static Buffer calloc(int capacity) { return new Buffer(alloc(capacity), capacity); }
    public static Buffer malloc(int capacity) { return calloc(capacity); }

    /** Struct buffer of vertices. get(int) is rewritten to return org.lwjgl.system.Struct in the class file (build.py). */
    public static class Buffer {
        final ByteBuffer mem;
        final int capacity;
        int position, limit;

        Buffer(ByteBuffer mem, int capacity) { this.mem = mem; this.capacity = capacity; this.limit = capacity; }

        public Object get(int index) { return new STBTTVertex(mem, index * SIZEOF); }
        public STBTTVertex vertexAt(int index) { return new STBTTVertex(mem, index * SIZEOF); }
        public int remaining() { return limit - position; }
        public int capacity() { return capacity; }
        public int position() { return position; }
        public int limit() { return limit; }
        public long address() { return MemoryUtil.memAddress(mem); }
        public void free() {}
        public void close() {}

        void set(int i, int type, int x, int y, int cx, int cy, int cx1, int cy1) {
            int o = i * SIZEOF;
            mem.putShort(o + X, (short) x); mem.putShort(o + Y, (short) y);
            mem.putShort(o + CX, (short) cx); mem.putShort(o + CY, (short) cy);
            mem.putShort(o + CX1, (short) cx1); mem.putShort(o + CY1, (short) cy1);
            mem.put(o + TYPE, (byte) type);
        }
    }
}
