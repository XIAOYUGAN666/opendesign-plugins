using System.Diagnostics;
using System.Text;
using System.Text.Json;
using Grasshopper.Kernel;
using Microsoft.CodeAnalysis;
using Microsoft.CodeAnalysis.CSharp.Scripting;
using Microsoft.CodeAnalysis.Scripting;
using Microsoft.CodeAnalysis.Scripting.Hosting;
using Rhino;
using Rhino.Geometry;

namespace RhinoMcpBridge.Functions;

/// <summary>Open declared input archives independently of the active document. The caller disposes each copy.</summary>
public sealed class ScriptArchives
{
    private readonly string[] _paths;
    internal ScriptArchives(string[] paths) => _paths = paths;

    public int Count => _paths.Length;

    public Rhino.FileIO.File3dm Read(int index)
    {
        if (index < 0 || index >= Count)
            throw new ArgumentOutOfRangeException(nameof(index), "Choose an entry in archive_files.");
        try
        {
            var file = Rhino.FileIO.File3dm.Read(_paths[index]);
            if (file is not null) return file;
        }
        catch (Exception error) when (error is System.IO.IOException or UnauthorizedAccessException or
            ArgumentException or System.Runtime.Serialization.SerializationException)
        {
            // Avoid exposing the resolved path to the client.
        }
        throw new System.IO.IOException($"Cannot read archive_files[{index}]. Check format and availability.");
    }
}

public sealed class RhinoCSharpScriptGlobals(RhinoDoc document, StringBuilder output, GH_Document? definition,
    string[] arguments, string[] archiveFiles)
{
    public string[] argv { get; } = arguments;

    public ScriptArchives archives { get; } = new(archiveFiles);

    public RhinoDoc doc { get; } = document;

    public ProfileTools profiles { get; } = new(document);

    public StringBuilder output { get; } = output;

    public GH_Document? gh { get; } = definition;
}

internal static class ExecuteRhinoCommonCSharp
{
    private const string ScriptName = "RhinoMcp.csx";
    private static readonly ScriptOptions Options = ScriptOptions
        .Default
        .WithFilePath(ScriptName)
        .WithFileEncoding(Encoding.UTF8)
        .WithEmitDebugInformation(true)
        .WithImports(
            "System",
            "System.Collections.Generic",
            "System.Linq",
            "System.Text",
            "Rhino",
            "Rhino.Geometry",
            "Rhino.DocObjects",
            "Rhino.Commands"
        )
        .AddReferences(
            typeof(object).Assembly,
            typeof(Enumerable).Assembly,
            typeof(StringBuilder).Assembly,
            typeof(RhinoDoc).Assembly,
            typeof(GH_Document).Assembly,
            typeof(Point3d).Assembly
        );

    [McpCommand("execute_rhinocommon_csharp_code", ReadOnly = false, SupportsDryRun = false)]
    internal static object Execute(RequestContext context, JsonElement parameters)
    {
        var code = NativeFunctions.Text(parameters, "code");
        if (string.IsNullOrWhiteSpace(code))
        {
            throw new NativeCommandException("invalidParameters", "C# code is required.");
        }

        var arguments = NativeFunctions.ScriptArguments(parameters);
        var archiveFiles = NativeFunctions.ScriptArguments(parameters, "archive_files");
        return NativeFunctions.Mutate(context, "Execute MCP RhinoCommon C# code", () =>
            RunScript(context.RhinoDocument, code!, context.CancellationToken, context.ScriptDefinition, arguments, archiveFiles));
    }

    internal static Dictionary<string, object?> RunScript(
        RhinoDoc document, string code, CancellationToken token, GH_Document? definition, string[] arguments,
        string[] archiveFiles)
    {
        var output = new StringBuilder();
        try
        {
            token.ThrowIfCancellationRequested();
            // Rhino may load the plug-in into its own AssemblyLoadContext. A second copy
            // of the Bridge would give the compiled script an incompatible globals type.
            using var loader = new InteractiveAssemblyLoader();
            loader.RegisterDependency(typeof(RhinoCSharpScriptGlobals).Assembly);
            loader.RegisterDependency(typeof(RhinoDoc).Assembly);
            loader.RegisterDependency(typeof(GH_Document).Assembly);
            CSharpScript.Create(code, Options, typeof(RhinoCSharpScriptGlobals), loader)
                .RunAsync(new RhinoCSharpScriptGlobals(document, output, definition, arguments, archiveFiles),
                    cancellationToken: token)
                .GetAwaiter().GetResult();
            return Result("completed", "C# code executed successfully.");
        }
        catch (CompilationErrorException exception)
        {
            var errors = exception.Diagnostics
                .Where(error => error.Severity == DiagnosticSeverity.Error).Take(8).ToArray();
            var first = errors.FirstOrDefault(error => error.Location.IsInSource);
            var message = string.Join(" ", errors.Select(error =>
            {
                var span = error.Location.GetLineSpan().StartLinePosition;
                var where = error.Location.IsInSource ? $"({span.Line + 1},{span.Character + 1})" : "";
                return $"{error.Id}{where}: {error.GetMessage()}";
            }));
            var start = first?.Location.GetLineSpan().StartLinePosition;
            return Result("compilationError", "C# compilation failed. " + message,
                start?.Line + 1, start?.Character + 1);
        }
        catch (OperationCanceledException)
        {
            return Result("cancelled", "C# execution was cancelled.");
        }
        catch (Exception exception)
        {
            var frame = new StackTrace(exception, true).GetFrames()?.FirstOrDefault(item =>
                item.GetFileName() == ScriptName && item.GetFileLineNumber() > 0);
            return Result("runtimeError", $"{exception.GetType().Name}: {exception.Message}",
                frame?.GetFileLineNumber(), frame?.GetFileColumnNumber());
        }

        Dictionary<string, object?> Result(string category, string message, int? line = null, int? column = null)
        {
            var result = new Dictionary<string, object?>
            {
                ["success"] = category == "completed",
                ["category"] = category,
                ["output"] = output.ToString(),
                ["message"] = message,
            };
            if (line > 0) result["line"] = line;
            if (column > 0) result["column"] = column;
            return result;
        }
    }
}
