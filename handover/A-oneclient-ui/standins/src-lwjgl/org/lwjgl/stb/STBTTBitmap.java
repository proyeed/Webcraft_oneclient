package org.lwjgl.stb;

import java.nio.ByteBuffer;

/** Webcraft stand-in for LWJGL's stbtt__bitmap (w, h, stride, pixels). */
public class STBTTBitmap {
    int w, h, stride;
    ByteBuffer pixels;

    public static STBTTBitmap calloc() { return new STBTTBitmap(); }
    public static STBTTBitmap malloc() { return new STBTTBitmap(); }
    public STBTTBitmap set(int w, int h, int stride, ByteBuffer pixels) { this.w = w; this.h = h; this.stride = stride; this.pixels = pixels; return this; }
    public int w() { return w; }
    public int h() { return h; }
    public int stride() { return stride; }
    public ByteBuffer pixels(int capacity) { return pixels; }
    public void free() {}
    public void close() {}
}
