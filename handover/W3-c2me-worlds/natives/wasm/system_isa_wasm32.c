// W3: C2ME's ISA query for the wasm32 build of c2me-opts-natives-math. Same contract as C2ME's
// system_isa_aarch64.c (which is compiled only for __aarch64__): one target, index 0 = GENERIC ("_generic").
#include <stdint.h>

#ifdef __wasm__
int32_t c2me_natives_get_system_isa(_Bool allowAVX512) {
    (void) allowAVX512;
    return 0;
}
#endif

typedef int make_iso_compiler_happy;
