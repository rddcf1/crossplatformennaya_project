using System.Runtime.InteropServices;

internal static class Native
{
    [DllImport("practice", CallingConvention = CallingConvention.Cdecl)]
    internal static extern uint rnd(ref uint state);
    [DllImport("practice", CallingConvention = CallingConvention.Cdecl)]
    internal static extern double sum([In] double[] values, UIntPtr count, double start);
    [DllImport("practice", CallingConvention = CallingConvention.Cdecl)]
    internal static extern float rsqrt(float value);
    [DllImport("practice", CallingConvention = CallingConvention.Cdecl)]
    internal static extern int smooth([In] double[] values, [Out] double[] output, UIntPtr count, double alpha);

    private static void Check(bool condition)
    {
        if (!condition) throw new Exception("Native binding test failed");
    }

    public static void Main(string[] args)
    {
        // Explicit path avoids changing system library search settings.
        string path = args.Length > 0 ? Path.GetFullPath(args[0]) :
            Path.GetFullPath(Path.Combine("build", OperatingSystem.IsMacOS() ? "libpractice.dylib" : "libpractice.so"));
        IntPtr handle = NativeLibrary.Load(path);
        NativeLibrary.SetDllImportResolver(typeof(Native).Assembly,
            (name, assembly, search) => name == "practice" ? handle : IntPtr.Zero);
        uint state = 1;
        Check(rnd(ref state) == 270369);
        double[] values = { 10, 20, 30, 40 };
        double[] result = new double[values.Length];
        Check(sum(values, (UIntPtr)values.Length, 5) == 105);
        Check(Math.Abs(rsqrt(4) - 0.5) < 0.001);
        Check(smooth(values, result, (UIntPtr)values.Length, 0.5) == 0);
        Check(result.SequenceEqual(new double[] { 10, 15, 22.5, 31.25 }));
        Check(smooth(values, result, (UIntPtr)values.Length, -1) == -1);
        Console.WriteLine("Task 12 C#: PASS");
        Console.WriteLine("sum = " + sum(values, (UIntPtr)values.Length, 0));
        Console.WriteLine("rsqrt(4) = " + rsqrt(4));
        Console.WriteLine("smooth = " + string.Join(", ", result));
        // Library lives until process exit, as required by cached P/Invoke calls.
    }
}
