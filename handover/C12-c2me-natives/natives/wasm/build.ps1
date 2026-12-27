# C12: build C2ME's c2me-opts-natives-math for wasm32 with W3's Zig toolchain (unchanged flags from W3's build.ps1),
# from C12's copy of C2ME's native sources (natives\src = W3's copy + includes\noise263.h + the 26.3 exports appended
# to exports.c). Keeps every W3 / C2ME export and adds the three 26.3 kernels.
# Output: natives\wasm\c2me-opts-natives-math-263.wasm
$N = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C12-c2me-natives\natives'
$Z = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\toolchain\zig-x86_64-windows-0.17.1\zig.exe'
$out = "$N\wasm\c2me-opts-natives-math-263.wasm"
$exports = @('c2me_natives_get_system_isa','c2me_natives_noise_perlin_sample_generic','c2me_natives_noise_perlin_double_generic',
  'c2me_natives_noise_perlin_double_batch_generic','c2me_natives_noise_interpolated_generic','c2me_natives_end_islands_sample_generic',
  'c2me_natives_biome_access_sample_generic','c2me_natives_aquifer_refreshDistPosIdx_generic','c2me_natives_biome_search_tree_calc_args_generic',
  'c2me_natives_noise_stack_263_get_generic','c2me_natives_noise_stack_263_add_to_volume_generic','c2me_natives_end_islands_263_sample_generic',
  '__heap_base','__data_end') | % { "-Wl,--export=$_" }
& $Z cc -target wasm32-freestanding -O3 -ffreestanding -fno-math-errno -ffp-contract=off -nostdlib `
  -mbulk-memory -I "$N\src\includes" `
  '-Wl,--no-entry' @exports '-Wl,--initial-memory=16777216' '-Wl,--max-memory=268435456' '-Wl,--growable-table' `
  -o $out "$N\src\exports.c" "$N\src\flibc.c" "$N\wasm\system_isa_wasm32.c" "$N\wasm\wasm32_libm.c"
if ($LASTEXITCODE -ne 0) { "zig build failed $LASTEXITCODE"; exit 1 }
"built $out $((Get-Item $out).Length) bytes sha256 $((Get-FileHash $out -Algorithm SHA256).Hash)"
