import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.net.URL;
import java.net.URLClassLoader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Random;
import java.util.zip.ZipFile;

/**
 * INJ2: SimpleBitStorage get/set/getAndSet on the same random inputs in three versions, each in its own class loader:
 * Mojang's 26.3 class, Webcraft's port view, and the class Webcraft's WebMixin.transform made with Lithium's mixins
 * (Mojang's bodies + Lithium's skipValidation redirect). In-range inputs must give equal results and equal raw data;
 * out-of-range inputs show what the validation does in each.
 * usage: SbsEquality <engine-classes.zip> <lithium.jar> <transformed SimpleBitStorage.class> <cp...>
 */
public final class SbsEquality {
	static final class One extends ClassLoader {
		private final ZipFile engine;
		private final byte[] sbs;
		private final boolean port;
		private final ZipFile lithium;

		One(ZipFile engine, ZipFile lithium, byte[] sbs, boolean port, ClassLoader parent) {
			super(parent);
			this.engine = engine;
			this.lithium = lithium;
			this.sbs = sbs;
			this.port = port;
		}

		@Override
		protected Class<?> loadClass(String name, boolean resolve) throws ClassNotFoundException {
			synchronized (getClassLoadingLock(name)) {
				Class<?> c = findLoadedClass(name);
				if (c != null) return c;
				String path = name.replace('.', '/');
				byte[] b = null;
				try {
					if (path.equals("net/minecraft/util/SimpleBitStorage")) {
						b = sbs != null ? sbs : read(engine, (port ? "port/" : "") + path + ".class");
					} else if (path.startsWith("net/minecraft/") || path.startsWith("org/apache/commons/lang3/")) {
						b = read(engine, path + ".class");
					} else if (path.startsWith("net/caffeinemc/")) {
						b = read(lithium, path + ".class");
					}
				} catch (Exception e) {
					throw new ClassNotFoundException(name, e);
				}
				if (b != null) {
					c = defineClass(name, b, 0, b.length);
				} else {
					c = getParent().loadClass(name);
				}
				if (resolve) resolveClass(c);
				return c;
			}
		}

		static byte[] read(ZipFile z, String n) throws Exception {
			var e = z.getEntry(n);
			return e == null ? null : z.getInputStream(e).readAllBytes();
		}
	}

	public static void main(String[] a) throws Exception {
		ZipFile engine = new ZipFile(a[0]), lithium = new ZipFile(a[1]);
		byte[] mixed = Files.readAllBytes(Path.of(a[2]));
		ClassLoader parent = SbsEquality.class.getClassLoader();
		Class<?>[] kinds = {
			new One(engine, lithium, null, false, parent).loadClass("net.minecraft.util.SimpleBitStorage"),
			new One(engine, lithium, null, true, parent).loadClass("net.minecraft.util.SimpleBitStorage"),
			new One(engine, lithium, mixed, false, parent).loadClass("net.minecraft.util.SimpleBitStorage")};
		String[] label = {"mojang", "port", "lithium(webmixin)"};
		Random random = new Random(26_3_93L);
		long ops = 0, mismatches = 0;
		for (int round = 0; round < 400; round++) {
			int bits = 1 + random.nextInt(31), size = 1 + random.nextInt(4096);
			Object[] s = new Object[3];
			Method[] get = new Method[3], set = new Method[3], gas = new Method[3], raw = new Method[3];
			for (int k = 0; k < 3; k++) {
				Constructor<?> ctor = kinds[k].getConstructor(int.class, int.class);
				s[k] = ctor.newInstance(bits, size);
				get[k] = kinds[k].getMethod("get", int.class);
				set[k] = kinds[k].getMethod("set", int.class, int.class);
				gas[k] = kinds[k].getMethod("getAndSet", int.class, int.class);
				raw[k] = kinds[k].getMethod("getRaw");
			}
			long mask = (1L << bits) - 1L;
			for (int i = 0; i < 200; i++) {
				int index = random.nextInt(size), value = (int) (random.nextLong() & mask);
				int op = random.nextInt(3);
				Object[] r = new Object[3];
				for (int k = 0; k < 3; k++) {
					r[k] = op == 0 ? get[k].invoke(s[k], index) : op == 1 ? set[k].invoke(s[k], index, value) : gas[k].invoke(s[k], index, value);
				}
				ops++;
				if (!java.util.Objects.equals(r[0], r[1]) || !java.util.Objects.equals(r[0], r[2])) mismatches++;
			}
			long[] d0 = (long[]) raw[0].invoke(s[0]), d1 = (long[]) raw[1].invoke(s[1]), d2 = (long[]) raw[2].invoke(s[2]);
			if (!java.util.Arrays.equals(d0, d1) || !java.util.Arrays.equals(d0, d2)) mismatches++;
		}
		System.out.println("in-range: ops " + ops + ", mismatches (results or raw data) " + mismatches);
		// Out of range: what each version does with index = size and value = mask + 1 (bits < 31)
		for (int k = 0; k < 3; k++) {
			Object s = kinds[k].getConstructor(int.class, int.class).newInstance(4, 64);
			String r1, r2;
			try {
				r1 = "set(64,1) returned";
				kinds[k].getMethod("set", int.class, int.class).invoke(s, 64, 1);
			} catch (java.lang.reflect.InvocationTargetException e) {
				r1 = "set(64,1) threw " + e.getCause().getClass().getSimpleName();
			}
			try {
				kinds[k].getMethod("set", int.class, int.class).invoke(s, 3, 16);
				r2 = "set(3,16) returned, get(3)=" + kinds[k].getMethod("get", int.class).invoke(s, 3) + ", get(4)=" + kinds[k].getMethod("get", int.class).invoke(s, 4);
			} catch (java.lang.reflect.InvocationTargetException e) {
				r2 = "set(3,16) threw " + e.getCause().getClass().getSimpleName();
			}
			System.out.println("out-of-range " + label[k] + ": " + r1 + "; " + r2);
		}
		System.out.println("loaded from: " + kinds[0].getClassLoader() + " / " + kinds[1].getClassLoader() + " / " + kinds[2].getClassLoader());
	}
}
