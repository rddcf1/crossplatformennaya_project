import java.io.File;
import java.util.Arrays;

/** Java 8-compatible JNI binding, including 32-bit Alpine Linux. */
public class Practice {
    public static native long rnd(long state);
    public static native double sum(double[] values, double start);
    public static native float rsqrt(float value);
    public static native double[] smooth(double[] values, double alpha);

    private static void check(boolean condition) {
        if (!condition) throw new AssertionError("JNI test failed");
    }
    public static void main(String[] args) {
        String extension = System.getProperty("os.name").startsWith("Mac") ? ".dylib" : ".so";
        System.load(new File("build/libpractice_jni" + extension).getAbsolutePath());
        long state = rnd(1);
        check(state == 270369L);
        check(rnd(state) == 67634689L);
        check(sum(new double[] {1, 2, 3}, 10) == 16);
        check(sum(new double[0], 7) == 7);
        check(Math.abs(rsqrt(4) - 0.5) < 0.001);
        double[] result = smooth(new double[] {10, 20, 30, 40}, 0.5);
        check(Arrays.equals(result, new double[] {10, 15, 22.5, 31.25}));
        check(smooth(new double[0], 0.5).length == 0);
        try {
            smooth(new double[] {1}, -1);
            throw new AssertionError("invalid alpha accepted");
        } catch (IllegalArgumentException expected) { }
        try {
            sum(null, 0);
            throw new AssertionError("null accepted");
        } catch (IllegalArgumentException expected) { }
        System.out.println("Task 12 Java: PASS");
        System.out.println("rnd(1) = " + state);
        System.out.println("sum = " + sum(new double[] {1, 2, 3}, 10));
        System.out.println("rsqrt(4) = " + rsqrt(4));
        System.out.println("smooth = " + Arrays.toString(result));
    }
}
