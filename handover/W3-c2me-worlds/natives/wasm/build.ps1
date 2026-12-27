# W3: build C2ME's c2me-opts-natives-math for wasm32 with Zig (clang), from C2ME's own sources in natives\src.
# Flags follow C2ME's CMakeLists.txt where they apply to wasm: -O3, -ffreestanding, -fno-math-errno,
# -ffp-contract=off (no FMA contraction: results must match the Java path bit for bit), -nostdlib (flibc.c is
# C2ME's own libc subset). Non-x86 targets get C2ME's "_generic" function suffix (target_macros.h).
# Output: natives\wasm\c2me-opts-natives-math.wasm
$N = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\natives'
$Z = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\toolchain\zig-x86_64-windows-0.17.1\zig.exe'
$out = "$N\wasm\c2me-opts-natives-math.wasm"
& $Z cc -target wasm32-freestanding -O3 -ffreestanding -fno-math-errno -ffp-contract=off -nostdlib `
  -mbulk-memory -I "$N\src\includes" `
  '-Wl,--no-entry' '-Wl,--export=c2me_natives_get_system_isa' '-Wl,--export=c2me_natives_noise_perlin_sample_generic' '-Wl,--export=c2me_natives_noise_perlin_double_generic' '-Wl,--export=c2me_natives_noise_perlin_double_batch_generic' '-Wl,--export=c2me_natives_noise_interpolated_generic' '-Wl,--export=c2me_natives_end_islands_sample_generic' '-Wl,--export=c2me_natives_biome_access_sample_generic' '-Wl,--export=c2me_natives_aquifer_refreshDistPosIdx_generic' '-Wl,--export=c2me_natives_biome_search_tree_calc_args_generic' '-Wl,--export=__heap_base' '-Wl,--export=__data_end' '-Wl,--initial-memory=16777216' '-Wl,--max-memory=268435456' '-Wl,--growable-table' `
  -o $out "$N\src\exports.c" "$N\src\flibc.c" "$N\wasm\system_isa_wasm32.c" "$N\wasm\wasm32_libm.c"
if ($LASTEXITCODE -ne 0) { "zig build failed $LASTEXITCODE"; exit 1 }
"built $out $((Get-Item $out).Length) bytes"
