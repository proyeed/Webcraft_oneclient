import java.io.DataInputStream;
import java.io.FileInputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

/** S33: the same S33Probe.run on the desktop JVM (reference). usage: java S33Ref corpus.bin out.txt [max] */
public final class S33Ref {
	public static void main(String[] a) throws Exception {
		byte[] all = Files.readAllBytes(Path.of(a[0]));
		java.nio.ByteBuffer b = java.nio.ByteBuffer.wrap(all).order(java.nio.ByteOrder.LITTLE_ENDIAN);
		int n = b.getInt();
		if (a.length > 2) n = Math.min(n, Integer.parseInt(a[2]));
		String[] in = new String[n];
		for (int i = 0; i < n; i++) {
			int len = b.getInt();
			in[i] = new String(all, b.position(), len, StandardCharsets.ISO_8859_1);
			b.position(b.position() + len);
		}
		Files.writeString(Path.of(a[1]), S33Probe.run(in, 0), StandardCharsets.UTF_8);
	}
}
