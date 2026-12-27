// C12: C2ME natives-math kernels for Minecraft 26.3's float noise (Webcraft beta.90 / beta.93).
//
// 26.3 replaced 26.2's double ImprovedNoise / PerlinNoise octaves with float math: PerlinNoise extends GradientNoise
// (byte perms, double offsets, float relative coordinates, Mth.smoothstep / Mth.lerp3 on floats), octaves are
// NoiseStack layers (noise, double frequency, float amplitude), BlendedNoise's octave stacks are NoiseStack layers of
// SmearedPerlinNoise, and EndIslandFunction samples a SimplexNoise (double math, byte perms) per section column.
// Every function below is a line-for-line copy of the 26.3 Java (read from Webcraft's beta.90 port classes and
// Mojang's 26.3 classes, which agree on this math), so the result matches Java bit for bit when compiled with
// -ffp-contract=off (no FMA) on a target without excess precision (wasm32, x86_64 SSE). Java semantics reproduced:
// (float)/(int) casts, int overflow wrap, Math.min / Math.max NaN and signed-zero rules, Webcraft's Mth.floor.
#pragma once

#include <stdint.h>

// ---- Java helpers ----------------------------------------------------------------------------------------------

static inline int32_t j263_d2i(const double v) { // Java (int) cast: NaN -> 0, saturating
    if (v != v) return 0;
    if (v >= 2147483647.0) return 2147483647;
    if (v <= -2147483648.0) return (int32_t) 0x80000000u;
    return (int32_t) v;
}

static inline int32_t j263_floor(const double v) { // Webcraft port Mth.floor(double)
    const int32_t i = j263_d2i(v);
    return (v < (double) i && i != (int32_t) 0x80000000u) ? i - 1 : i;
}

static inline uint32_t j263_fbits(const float f) { union { float f; uint32_t u; } c = { f }; return c.u; }

static inline float j263_fmax(const float a, const float b) { // java.lang.Math.max(float, float)
    if (a != a) return a;
    if (a == 0.0F && b == 0.0F && j263_fbits(a) == 0x80000000u) return b;
    return a >= b ? a : b;
}

static inline float j263_fmin(const float a, const float b) { // java.lang.Math.min(float, float)
    if (a != a) return a;
    if (a == 0.0F && b == 0.0F && j263_fbits(b) == 0x80000000u) return b;
    return a <= b ? a : b;
}

static inline float j263_smoothstep(const float x) { return x * x * x * (x * (x * 6.0F - 15.0F) + 10.0F); }

static inline float j263_lerp(const float a, const float p0, const float p1) { return p0 + a * (p1 - p0); }

static inline float j263_lerp3(const float a1, const float a2, const float a3,
                               const float x000, const float x100, const float x010, const float x110,
                               const float x001, const float x101, const float x011, const float x111) {
    return j263_lerp(a3, j263_lerp(a2, j263_lerp(a1, x000, x100), j263_lerp(a1, x010, x110)),
                     j263_lerp(a2, j263_lerp(a1, x001, x101), j263_lerp(a1, x011, x111)));
}

// GradientNoise.wrap(double); farlands = SharedConstants.DEBUG_ENABLE_FARLANDS
static inline double j263_wrap(const double x, const int32_t farlands) {
    if (farlands) return x;
    const double HALF_ROUND_OFF = 16777215.999999998; // Math.nextDown(1.6777216E7)
    return (x >= -HALF_ROUND_OFF && x < HALF_ROUND_OFF) ? x : x - __builtin_floor(x / 3.3554432E7 + 0.5) * 3.3554432E7;
}

// GradientNoise.GRADIENT
static const int8_t j263_grad[16][3] = {
    {1, 1, 0}, {-1, 1, 0}, {1, -1, 0}, {-1, -1, 0}, {1, 0, 1}, {-1, 0, 1}, {1, 0, -1}, {-1, 0, -1},
    {0, 1, 1}, {0, -1, 1}, {0, 1, -1}, {0, -1, -1}, {1, 1, 0}, {0, -1, 1}, {-1, 1, 0}, {0, -1, -1}
};

static inline int32_t j263_permute(const uint8_t *const perms, const int32_t x) { return perms[x & 0xFF]; }

// Gradient.dot(float, float, float): x * X + y * Y + z * Z with int components promoted to float
static inline float j263_dotf(const int32_t hash, const float x, const float y, const float z) {
    const int8_t *g = j263_grad[hash & 15];
    return (float) g[0] * x + (float) g[1] * y + (float) g[2] * z;
}

// ---- data layout (written by BindingsTemplate.noise_stack_263$create) ------------------------------------------
// header (64 bytes): int32 count, int32 kind (0 = PerlinNoise layers, 1 = SmearedPerlinNoise layers), int32 farlands
// layer i at 64 + 64 * i: double offsetX, offsetY, offsetZ, frequency, fudgeYScale; float amplitude
// perms of layer i at 64 + 64 * count + 256 * i (GradientNoise.perms, 256 bytes)

typedef struct noise_stack_263_layer {
    double offsetX, offsetY, offsetZ, frequency, fudgeYScale;
    float amplitude;
    int32_t pad[5];
} noise_stack_263_layer_t;

typedef struct noise_stack_263 {
    int32_t count;
    int32_t kind;
    int32_t farlands;
    int32_t pad[13];
} noise_stack_263_t;

_Static_assert(sizeof(noise_stack_263_layer_t) == 64, "layer size");
_Static_assert(sizeof(noise_stack_263_t) == 64, "header size");

static inline const noise_stack_263_layer_t *j263_layer(const noise_stack_263_t *d, const int32_t i) {
    return (const noise_stack_263_layer_t *) ((const uint8_t *) d + 64 + 64 * i);
}

static inline const uint8_t *j263_perms(const noise_stack_263_t *d, const int32_t i) {
    return (const uint8_t *) d + 64 + 64 * d->count + 256 * i;
}

// PerlinNoise.sampleAndLerp
static inline float j263_sample_and_lerp(const uint8_t *const p, const int32_t x, const int32_t y, const int32_t z,
                                         const float rx, const float ry, const float rz, const float ory) {
    const int32_t x0 = j263_permute(p, x);
    const int32_t x1 = j263_permute(p, x + 1);
    const int32_t xy00 = j263_permute(p, x0 + y);
    const int32_t xy01 = j263_permute(p, x0 + y + 1);
    const int32_t xy10 = j263_permute(p, x1 + y);
    const int32_t xy11 = j263_permute(p, x1 + y + 1);
    const float d000 = j263_dotf(j263_permute(p, xy00 + z), rx, ry, rz);
    const float d100 = j263_dotf(j263_permute(p, xy10 + z), rx - 1.0F, ry, rz);
    const float d010 = j263_dotf(j263_permute(p, xy01 + z), rx, ry - 1.0F, rz);
    const float d110 = j263_dotf(j263_permute(p, xy11 + z), rx - 1.0F, ry - 1.0F, rz);
    const float d001 = j263_dotf(j263_permute(p, xy00 + z + 1), rx, ry, rz - 1.0F);
    const float d101 = j263_dotf(j263_permute(p, xy10 + z + 1), rx - 1.0F, ry, rz - 1.0F);
    const float d011 = j263_dotf(j263_permute(p, xy01 + z + 1), rx, ry - 1.0F, rz - 1.0F);
    const float d111 = j263_dotf(j263_permute(p, xy11 + z + 1), rx - 1.0F, ry - 1.0F, rz - 1.0F);
    return j263_lerp3(j263_smoothstep(rx), j263_smoothstep(ory), j263_smoothstep(rz),
                      d000, d100, d010, d110, d001, d101, d011, d111);
}

// PerlinNoise.get(double, double, double)
static inline float j263_perlin_get(const uint8_t *const p, const noise_stack_263_layer_t *const l, const int32_t fl,
                                    const double _x, const double _y, const double _z) {
    const double x = j263_wrap(_x, fl) + l->offsetX;
    const double y = j263_wrap(_y, fl) + l->offsetY;
    const double z = j263_wrap(_z, fl) + l->offsetZ;
    const int32_t fx = j263_floor(x), fy = j263_floor(y), fz = j263_floor(z);
    const float rx = (float) (x - (double) fx);
    const float ry = (float) (y - (double) fy);
    const float rz = (float) (z - (double) fz);
    return j263_sample_and_lerp(p, fx, fy, fz, rx, ry, rz, ry);
}

// SmearedPerlinNoise.computeFudgeY
static inline double j263_fudge_y(const double fudgeYScale, const double originalY, const double relativeY) {
    const double limit = (originalY >= 0.0 && originalY < relativeY) ? originalY : relativeY;
    return (double) j263_floor(limit / fudgeYScale + (double) 1.0E-7F) * fudgeYScale;
}

// SmearedPerlinNoise.get(double, double, double)
static inline float j263_smeared_get(const uint8_t *const p, const noise_stack_263_layer_t *const l, const int32_t fl,
                                     const double _x, const double _y, const double _z) {
    const double x = j263_wrap(_x, fl) + l->offsetX;
    const double y = j263_wrap(_y, fl) + l->offsetY;
    const double z = j263_wrap(_z, fl) + l->offsetZ;
    const int32_t fx = j263_floor(x), fy = j263_floor(y), fz = j263_floor(z);
    const float rx = (float) (x - (double) fx);
    const double ry = y - (double) fy;
    const float rz = (float) (z - (double) fz);
    const float fry = (float) (ry - j263_fudge_y(l->fudgeYScale, _y, ry));
    return j263_sample_and_lerp(p, fx, fy, fz, rx, fry, rz, (float) ry);
}

// NoiseStack.Perlin.get / NoiseStack.SmearedPerlin.get: value += layer.amplitude * layer.noise.get(x * f, y * f, z * f)
static inline float math_noise_stack_263_get(const noise_stack_263_t *const d, const double x, const double y, const double z) {
    float value = 0.0F;
    const int32_t n = d->count;
    for (int32_t i = 0; i < n; i++) {
        const noise_stack_263_layer_t *l = j263_layer(d, i);
        const double f = l->frequency;
        const float v = d->kind == 1
                ? j263_smeared_get(j263_perms(d, i), l, d->farlands, x * f, y * f, z * f)
                : j263_perlin_get(j263_perms(d, i), l, d->farlands, x * f, y * f, z * f);
        value += l->amplitude * v;
    }
    return value;
}

// PerlinNoise.addToVolume / SmearedPerlinNoise.addToVolume for one layer (the Java loop, which only caches the
// per-floorY gradient terms; the values are the same as recomputing them)
static inline void j263_layer_add_to_volume(const uint8_t *const p, const noise_stack_263_layer_t *const l,
                                            const int32_t kind, const int32_t fl, float *const buf,
                                            const int32_t minX, const int32_t minY, const int32_t minZ,
                                            const int32_t stepX, const int32_t stepY, const int32_t stepZ,
                                            const int32_t sizeX, const int32_t sizeY, const int32_t sizeZ,
                                            const double xzScale, const double yScale, const float amplitude) {
    int32_t index = 0;
    for (int32_t iz = 0; iz < sizeZ; iz++) {
        const double z = j263_wrap((double) (minZ + iz * stepZ) * xzScale, fl) + l->offsetZ;
        const int32_t fz = j263_floor(z);
        const float rz = (float) (z - (double) fz);
        const float az = j263_smoothstep(rz);
        for (int32_t ix = 0; ix < sizeX; ix++) {
            const double x = j263_wrap((double) (minX + ix * stepX) * xzScale, fl) + l->offsetX;
            const int32_t fx = j263_floor(x);
            const float rx = (float) (x - (double) fx);
            const int32_t x0 = j263_permute(p, fx);
            const int32_t x1 = j263_permute(p, fx + 1);
            const float ax = j263_smoothstep(rx);
            for (int32_t iy = 0; iy < sizeY; iy++) {
                const double originalY = (double) (minY + iy * stepY) * yScale;
                const double y = j263_wrap(originalY, fl) + l->offsetY;
                const int32_t fy = j263_floor(y);
                float ry, ay;
                if (kind == 1) {
                    const double rYd = y - (double) fy;
                    ay = j263_smoothstep((float) rYd);
                    ry = (float) (rYd - j263_fudge_y(l->fudgeYScale, originalY, rYd));
                } else {
                    ry = (float) (y - (double) fy);
                    ay = j263_smoothstep(ry);
                }
                const int32_t xy00 = j263_permute(p, x0 + fy);
                const int32_t xy01 = j263_permute(p, x0 + fy + 1);
                const int32_t xy10 = j263_permute(p, x1 + fy);
                const int32_t xy11 = j263_permute(p, x1 + fy + 1);
                const int8_t *g000 = j263_grad[j263_permute(p, xy00 + fz) & 15];
                const int8_t *g100 = j263_grad[j263_permute(p, xy10 + fz) & 15];
                const int8_t *g010 = j263_grad[j263_permute(p, xy01 + fz) & 15];
                const int8_t *g110 = j263_grad[j263_permute(p, xy11 + fz) & 15];
                const int8_t *g001 = j263_grad[j263_permute(p, xy00 + fz + 1) & 15];
                const int8_t *g101 = j263_grad[j263_permute(p, xy10 + fz + 1) & 15];
                const int8_t *g011 = j263_grad[j263_permute(p, xy01 + fz + 1) & 15];
                const int8_t *g111 = j263_grad[j263_permute(p, xy11 + fz + 1) & 15];
                // Gradient.dotXz(x, z) = X * x + Z * z, then + (float) Y * relY
                const float d000 = (float) g000[0] * rx + (float) g000[2] * rz;
                const float d100 = (float) g100[0] * (rx - 1.0F) + (float) g100[2] * rz;
                const float d010 = (float) g010[0] * rx + (float) g010[2] * rz;
                const float d110 = (float) g110[0] * (rx - 1.0F) + (float) g110[2] * rz;
                const float d001 = (float) g001[0] * rx + (float) g001[2] * (rz - 1.0F);
                const float d101 = (float) g101[0] * (rx - 1.0F) + (float) g101[2] * (rz - 1.0F);
                const float d011 = (float) g011[0] * rx + (float) g011[2] * (rz - 1.0F);
                const float d111 = (float) g111[0] * (rx - 1.0F) + (float) g111[2] * (rz - 1.0F);
                const float v = j263_lerp3(ax, ay, az,
                                           d000 + (float) g000[1] * ry,
                                           d100 + (float) g100[1] * ry,
                                           d010 + (float) g010[1] * (ry - 1.0F),
                                           d110 + (float) g110[1] * (ry - 1.0F),
                                           d001 + (float) g001[1] * ry,
                                           d101 + (float) g101[1] * ry,
                                           d011 + (float) g011[1] * (ry - 1.0F),
                                           d111 + (float) g111[1] * (ry - 1.0F));
                buf[index] = buf[index] + amplitude * v;
                index++;
            }
        }
    }
}

// NoiseStack.Perlin / NoiseStack.SmearedPerlin addToVolume (Java fallback loop):
//   for each layer: layer.noise.addToVolume(buffer, volume, xzScale * f, yScale * f, amplitude * layer.amplitude)
// overwrite != 0: NoiseFunction.Sampler's buffer.fill(0.0F) first (fill + add, as 26.3 does when fillVolumeSimd is false)
static inline void math_noise_stack_263_add_to_volume(const noise_stack_263_t *const d, float *const buf,
                                                      const int32_t minX, const int32_t minY, const int32_t minZ,
                                                      const int32_t stepX, const int32_t stepY, const int32_t stepZ,
                                                      const int32_t sizeX, const int32_t sizeY, const int32_t sizeZ,
                                                      const double xzScale, const double yScale, const float amplitude,
                                                      const int32_t overwrite) {
    if (overwrite) {
        const int32_t total = sizeX * sizeY * sizeZ;
        for (int32_t i = 0; i < total; i++) buf[i] = 0.0F;
    }
    const int32_t n = d->count;
    for (int32_t i = 0; i < n; i++) {
        const noise_stack_263_layer_t *l = j263_layer(d, i);
        const double f = l->frequency;
        j263_layer_add_to_volume(j263_perms(d, i), l, d->kind, d->farlands, buf, minX, minY, minZ, stepX, stepY, stepZ,
                                 sizeX, sizeY, sizeZ, xzScale * f, yScale * f, amplitude * l->amplitude);
    }
}

// ---- EndIslandFunction (26.3) ----------------------------------------------------------------------------------
// data: double offsetX, offsetY, offsetZ (SimplexNoise's GradientNoise offsets; 0 for the island noise), then the
// 256-byte perms at offset 64.

typedef struct end_islands_263 {
    double offsetX, offsetY, offsetZ;
    int32_t pad[10];
} end_islands_263_t;

_Static_assert(sizeof(end_islands_263_t) == 64, "end islands header size");

static inline double j263_simplex_corner(const int32_t index, const double x, const double y, const double z, const double base) {
    double t0 = base - x * x - y * y - z * z;
    if (t0 < 0.0) return 0.0;
    t0 *= t0;
    const int8_t *g = j263_grad[index];
    return t0 * t0 * ((double) g[0] * x + (double) g[1] * y + (double) g[2] * z);
}

// SimplexNoise.get(double, double)
static inline float j263_simplex_get2(const end_islands_263_t *const d, const double _xin, const double _yin) {
    const uint8_t *p = (const uint8_t *) d + 64;
    const double SQRT_3 = __builtin_sqrt(3.0);
    const double F2 = 0.5 * (SQRT_3 - 1.0);
    const double G2 = (3.0 - SQRT_3) / 6.0;
    const double xin = _xin + d->offsetX;
    const double yin = _yin + d->offsetY;
    const double s = (xin + yin) * F2;
    const int32_t i = j263_floor(xin + s);
    const int32_t j = j263_floor(yin + s);
    const double t = (double) (int32_t) ((uint32_t) i + (uint32_t) j) * G2;
    const double X0 = (double) i - t;
    const double Y0 = (double) j - t;
    const double x0 = xin - X0;
    const double y0 = yin - Y0;
    int32_t i1, j1;
    if (x0 > y0) { i1 = 1; j1 = 0; } else { i1 = 0; j1 = 1; }
    const double x1 = x0 - (double) i1 + G2;
    const double y1 = y0 - (double) j1 + G2;
    const double x2 = x0 - 1.0 + 2.0 * G2;
    const double y2 = y0 - 1.0 + 2.0 * G2;
    const int32_t ii = i & 0xFF;
    const int32_t jj = j & 0xFF;
    const int32_t gi0 = j263_permute(p, ii + j263_permute(p, jj)) % 12;
    const int32_t gi1 = j263_permute(p, ii + i1 + j263_permute(p, jj + j1)) % 12;
    const int32_t gi2 = j263_permute(p, ii + 1 + j263_permute(p, jj + 1)) % 12;
    const double n0 = j263_simplex_corner(gi0, x0, y0, 0.0, 0.5);
    const double n1 = j263_simplex_corner(gi1, x1, y1, 0.0, 0.5);
    const double n2 = j263_simplex_corner(gi2, x2, y2, 0.0, 0.5);
    return (float) (70.0 * (n0 + n1 + n2));
}

float fmodf(float x, float y); // flibc.c (C2ME's libc subset): exact remainder, as Java's float %

// EndIslandFunction.getHeightValue(SimplexNoise, int sectionX, int sectionZ)
static inline float math_end_islands_263_height(const end_islands_263_t *const d, const int32_t sectionX, const int32_t sectionZ) {
    const int32_t chunkX = sectionX / 2;
    const int32_t chunkZ = sectionZ / 2;
    const int32_t subX = sectionX % 2;
    const int32_t subZ = sectionZ % 2;
    float doffs = -100.0F;
    for (int32_t xo = -12; xo <= 12; xo++) {
        for (int32_t zo = -12; zo <= 12; zo++) {
            // Java: long totalChunkX = chunkX + xo (int add with wrap, then widened)
            const int64_t txw = (int64_t) (int32_t) ((uint32_t) chunkX + (uint32_t) xo);
            const int64_t tzw = (int64_t) (int32_t) ((uint32_t) chunkZ + (uint32_t) zo);
            const uint64_t sq = (uint64_t) txw * (uint64_t) txw + (uint64_t) tzw * (uint64_t) tzw; // Java long wrap
            if ((int64_t) sq > 4096LL && j263_simplex_get2(d, (double) txw, (double) tzw) < -0.9F) {
                const float islandSize = fmodf(__builtin_fabsf((float) txw) * 3439.0F + __builtin_fabsf((float) tzw) * 147.0F, 13.0F) + 9.0F;
                const float xd = (float) (subX - xo * 2);
                const float zd = (float) (subZ - zo * 2);
                float nd = 100.0F - (float) __builtin_sqrt((double) (xd * xd + zd * zd)) * islandSize;
                nd = nd < -100.0F ? -100.0F : j263_fmin(nd, 80.0F); // Mth.clamp(float)
                doffs = j263_fmax(doffs, nd);
            }
        }
    }
    return doffs;
}

// EndIslandFunction.Sampler.sampleValue: (getHeightValue(noise, blockX / 8, blockZ / 8) - 8.0F) / 128.0F
static inline float math_end_islands_263_sample(const end_islands_263_t *const d, const int32_t blockX, const int32_t blockZ) {
    return (math_end_islands_263_height(d, blockX / 8, blockZ / 8) - 8.0F) / 128.0F;
}
