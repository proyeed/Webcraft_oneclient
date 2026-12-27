package com.ishland.c2me.opts.natives_math.common;

// W3 port (conductor ruling 2026-12-25 19:50): C2ME's ISA selection learns the browser as a platform.
// Webcraft's JVM reports os.arch "wasm", which NativeLoader.normalizeArch maps to "unknown"; C2ME's switch then has no
// case and NativeLoader's static init would fail on a null target. The added case returns C2ME's own single-target
// enum whose only constant is GENERIC("_generic", natively supported): the target C2ME's non-x86 native build uses,
// and the suffix the wasm32 build of C2ME's sources exports (natives\wasm\build.ps1; target_macros.h gives every
// non-x86_64 build the "_generic" suffix). A source port can only replace a class of the jar, not add one, so the
// existing ISA_aarch64 enum (one GENERIC constant, nothing aarch64-specific in it) stands for the wasm32 target.
// x86_64 and aarch64 are unchanged; any other arch still gets null, as in C2ME.
import com.ishland.c2me.opts.natives_math.common.isa.ISA_aarch64;
import com.ishland.c2me.opts.natives_math.common.isa.ISA_x86_64;

public interface ISATarget {
   int ordinal();

   String getSuffix();

   boolean isNativelySupported();

   static Class<? extends Enum<? extends ISATarget>> getInstance() {
      String arch = NativeLoader.NORMALIZED_ARCH;
      if ("x86_64".equals(arch)) {
         return ISA_x86_64.class;
      }
      if ("aarch_64".equals(arch)) {
         return ISA_aarch64.class;
      }
      if ("unknown".equals(arch) && "wasm".equals(System.getProperty("os.arch"))) {
         return ISA_aarch64.class; // wasm32: GENERIC, "_generic"
      }
      return null;
   }
}
