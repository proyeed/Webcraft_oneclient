# C12 TEST BUILD ONLY (not shipped): C2ME's natives with the C12 kernels for windows-x86_64, flags as C2ME's
# CMakeLists.txt (-O3 -ffp-contract=off -fno-math-errno -ffreestanding -nostdlib), so the desktop JVM's real
# java.lang.foreign can drive C2ME's real Bindings class in test\DesktopBindings.java. -U__x86_64__ selects
# target_macros.h's single _generic target (as the wasm build gets), so the export names match the wasm build's.
$N = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C12-c2me-natives\natives'
$Z = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\toolchain\zig-x86_64-windows-0.17.1\zig.exe'
& $Z cc -target x86_64-windows-gnu -shared -O3 -ffreestanding -fno-math-errno -ffp-contract=off -nostdlib -mno-stack-arg-probe -U__x86_64__ `
  -I "$N\src\includes" -o "$N\x86_64\c2me-natives-c12-test.dll" "$N\src\exports.c" "$N\src\flibc.c" "$N\wasm\system_isa_wasm32.c" "$N\wasm\wasm32_libm.c" 2>&1 | Select-String 'error'
"rc $LASTEXITCODE"

