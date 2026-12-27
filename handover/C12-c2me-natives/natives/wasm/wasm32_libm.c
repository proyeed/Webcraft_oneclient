// W3: the two libm functions C2ME's sources reach through __builtin_fminf / __builtin_fmaxf (ext_math.h) that clang
// lowers to instructions on x86_64 / aarch64 but to library calls on wasm32. C semantics (C11 7.12.12, IEEE 754
// minNum / maxNum): a NaN operand is ignored; +0 is treated as larger than -0, as aarch64's fminnm / fmaxnm do. Wasm's
// own f32.min / f32.max propagate NaN, so they are not used here.
#include <stdint.h>

static inline int isnan_f(float x) { return x != x; }
static inline uint32_t bits(float x) { union { float f; uint32_t u; } v = { x }; return v.u; }

float fmaxf(float x, float y) {
    if (isnan_f(x)) return y;
    if (isnan_f(y)) return x;
    if (x == y) return (bits(x) & 0x80000000u) ? y : x; // +0 over -0
    return x > y ? x : y;
}

float fminf(float x, float y) {
    if (isnan_f(x)) return y;
    if (isnan_f(y)) return x;
    if (x == y) return (bits(x) & 0x80000000u) ? x : y; // -0 under +0
    return x < y ? x : y;
}
