import java.nio.*; import java.nio.file.*; import org.lwjgl.stb.*;
public class Cnt { public static void main(String[] a) throws Exception { SdfDump.main(a);
 System.out.printf("pixels %d, crossings/px %.2f, dist verts/px %.2f, dist verts kept/px %.3f, verts total %d%n", STBTruetype.CP, STBTruetype.CC/(double)STBTruetype.CP, STBTruetype.CD/(double)STBTruetype.CP, STBTruetype.CDK/(double)STBTruetype.CP, STBTruetype.CV); } }
