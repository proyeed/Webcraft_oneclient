package com.ishland.c2me.opts.natives_math.common;
// C12 TEST-ONLY STUB of C2ME's NativeLoader for the desktop run: the linker, the C12 x86_64 test DLL as the library
// lookup, and the single "_generic" target (the same suffix the browser's wasm build uses). Never shipped.
import java.lang.foreign.*;
public class NativeLoader {
   public static final Linker linker = Linker.nativeLinker();
   public static final SymbolLookup lookup = SymbolLookup.libraryLookup(java.nio.file.Path.of(System.getProperty("c12.dll")), Arena.global());
   public static final ISATarget currentMachineTarget = com.ishland.c2me.opts.natives_math.common.isa.ISA_aarch64.GENERIC;
}
