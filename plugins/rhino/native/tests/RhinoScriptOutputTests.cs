using System.Reflection;
using System.Runtime.CompilerServices;
using Xunit;

namespace RhinoMcpBridge.Tests;

public sealed class RhinoScriptOutputTests
{
    [Fact]
    public void Roslyn_distinguishes_compile_errors_partial_writes_and_corrected_execution()
    {
        // Roslyn submissions are non-collectible and cannot reference a collectible globals assembly.
        using var native = NativeTestAssembly.Load(collectible: false);
        var type = BridgeTestSupport.RequireType(native, "RhinoMcpBridge.Functions.ExecuteRhinoCommonCSharp");
        var run = type.GetMethod("RunScript", BindingFlags.Static | BindingFlags.NonPublic);
        Assert.NotNull(run);
        var document = RuntimeHelpers.GetUninitializedObject(run.GetParameters()[0].ParameterType);
        GC.SuppressFinalize(document);

        Dictionary<string, object?> Run(string source, CancellationToken token) =>
            (Dictionary<string, object?>)run.Invoke(null, [document, source, token, null, Array.Empty<string>(), Array.Empty<string>()])!;

        var values = new[] { "preview", "a\"b", "柱\n端", "" };
        var arguments = (Dictionary<string, object?>)run.Invoke(null, [
            document, "output.Append(string.Join(\"|\", argv));", TestContext.Current.CancellationToken, null, values, Array.Empty<string>()
        ])!;
        Assert.Equal(string.Join("|", values), arguments["output"]);
        Assert.Equal("0", Run("output.Append(argv.Length);", TestContext.Current.CancellationToken)["output"]);

        Assert.Equal("0", Run("output.Append(archives.Count);", TestContext.Current.CancellationToken)["output"]);

        var compile = Run("output.AppendLine(\"never\");\nmissing();", TestContext.Current.CancellationToken);
        Assert.Equal(false, compile["success"]);
        Assert.Equal("compilationError", compile["category"]);
        Assert.Equal(2, compile["line"]);
        Assert.Equal(1, compile["column"]);
        Assert.Contains("CS0103", (string)compile["message"]!);
        Assert.Equal("", compile["output"]);

        var runtime = Run("output.AppendLine(\"first\");\nthrow new InvalidOperationException(\"bad layer\");", TestContext.Current.CancellationToken);
        Assert.Equal(false, runtime["success"]);
        Assert.Equal("runtimeError", runtime["category"]);
        Assert.True(((string)runtime["message"]!).Contains("InvalidOperationException"), (string)runtime["message"]!);
        Assert.Contains("bad layer", (string)runtime["message"]!);
        Assert.Equal(2, runtime["line"]);
        Assert.Contains("first", (string)runtime["output"]!);

        var cancelled = Run("output.AppendLine(\"never\");", new CancellationToken(true));
        Assert.Equal(false, cancelled["success"]);
        Assert.Equal("cancelled", cancelled["category"]);
        Assert.Equal("", cancelled["output"]);

        var corrected = Run("output.AppendLine(gh == null ? \"fixed\" : \"unexpected\");", TestContext.Current.CancellationToken);
        Assert.Equal(true, corrected["success"]);
        Assert.Contains("fixed", (string)corrected["output"]!);

        // Constructing a GH_Document starts Rhino's native runtime. Compile against
        // its actual type and read the unbound case in this isolated fixture.
        var unbound = Run("output.AppendLine(gh?.DocumentID.ToString() ?? typeof(Grasshopper.Kernel.GH_Document).Name);",
            TestContext.Current.CancellationToken);
        Assert.True((bool)unbound["success"]!, (string)unbound["message"]!);
        Assert.Contains("GH_Document", (string)unbound["output"]!);
    }

    [Fact]
    public void Python_false_keeps_traceback_location_and_prior_output_without_guessing_missing_lines()
    {
        using var native = NativeTestAssembly.Load();
        var type = BridgeTestSupport.RequireType(native, "RhinoMcpBridge.Functions.ExecuteRhinoscript");
        var report = type.GetMethod("Result", BindingFlags.Static | BindingFlags.NonPublic);
        Assert.NotNull(report);
        Dictionary<string, object?> Report(string output, Exception? exception = null) =>
            (Dictionary<string, object?>)report.Invoke(null, [false, output, exception, null])!;

        var failed = Report("first\nTraceback (most recent call last):\n  File \"<string>\", line 3, in <module>\nValueError: bad layer\n");
        Assert.Equal("runtimeError", failed["category"]);
        Assert.Equal(3, failed["line"]);
        Assert.Contains("ValueError", (string)failed["message"]!);
        Assert.Contains("first", (string)failed["output"]!);
        var unknown = Report("changed line 12");
        Assert.False(unknown.ContainsKey("line"));
        Assert.Contains("false", (string)unknown["message"]!);
        var thrown = Report("partial", new ArgumentException("bad input"));
        Assert.Contains("ArgumentException", (string)thrown["message"]!);
        Assert.False(thrown.ContainsKey("line"));
        Assert.Equal("cancelled", Report("", new OperationCanceledException())["category"]);
    }

    // Captured from Rhino 8's PythonScript.GetStackTraceFromException. The bundled
    // engine exposes the syntax position through its exception, not RhinoCommon.
    private sealed class SyntaxErrorException : Exception
    {
        public int Column => 4;
    }

    [Fact]
    public void Python_uses_the_engine_location_without_leaking_trace_or_trusting_printed_positions()
    {
        using var native = NativeTestAssembly.Load();
        var type = BridgeTestSupport.RequireType(native, "RhinoMcpBridge.Functions.ExecuteRhinoscript");
        var report = type.GetMethod("Result", BindingFlags.Static | BindingFlags.NonPublic)!;
        const string printed = "first\n  File \"<string>\", line 302, in fake\n";
        Dictionary<string, object?> Report(Exception error, string? trace) =>
            (Dictionary<string, object?>)report.Invoke(null, [false, printed, error, trace])!;

        var syntax = Report(new SyntaxErrorException(),
            "  File \"\", line 2\r\n    if :\r\n       ^\r\nSyntaxError: unexpected token ':'");
        Assert.Equal("compilationError", syntax["category"]);
        Assert.Equal(2, syntax["line"]);
        Assert.Equal(4, syntax["column"]);
        Assert.Equal(printed, syntax["output"]);
        var runtime = Report(new InvalidOperationException("bad input"),
            "Traceback:\r\n  line 47, in imported, \"private.py\"\r\n  line 2, in boom, \"<string>\"\r\n  line 3, in <module>, \"<string>\"\r\n");
        Assert.Equal("runtimeError", runtime["category"]);
        Assert.Equal(2, runtime["line"]);
        Assert.False(runtime.ContainsKey("column"));
        Assert.DoesNotContain("private.py", (string)runtime["message"]!);
        var external = Report(new SyntaxErrorException(), "  File \"private.py\", line 8\r\n");
        Assert.False(external.ContainsKey("line"));
        Assert.False(external.ContainsKey("column"));
        var missing = Report(new InvalidOperationException(), null);
        Assert.False(missing.ContainsKey("line"));
    }

    [Fact]
    public void Python_print_echoes_are_removed_in_order_without_removing_command_output()
    {
        using var native = NativeTestAssembly.Load();
        var type = native.Assembly.GetType("RhinoMcpBridge.Functions.ExecuteRhinoscript", throwOnError: true)!;
        var deduplicate = type.GetMethod("WithoutEchoedPrints", BindingFlags.Static | BindingFlags.NonPublic)!;
        var result = (string[])deduplicate.Invoke(null,
            [new[] { "Command: _Length", "first\r\n", "Length = 2", "second", "second" }, "first\r\nsecond\n"])!;
        Assert.Equal(new[] { "Command: _Length", "Length = 2", "second" }, result);
    }
}
