using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using Rhino;
using Rhino.Runtime;

namespace RhinoMcpBridge.Functions;

internal static class ExecuteRhinoscript
{
    [McpCommand("execute_rhinoscript_python_code", ReadOnly = false, SupportsDryRun = false)]
    internal static object Execute(RequestContext context, JsonElement parameters)
    {
        var code = NativeFunctions.Text(parameters, "code");
        if (string.IsNullOrWhiteSpace(code))
            throw new NativeCommandException("invalid_argument", "Python code is required.");

        var arguments = NativeFunctions.ScriptArguments(parameters);
        var archives = new ScriptArchives(NativeFunctions.ScriptArguments(parameters, "archive_files"));
        return NativeFunctions.Mutate(context, "Execute MCP RhinoScript Python code", () =>
        {
            var script = PythonScript.Create()
                ?? throw new NativeCommandException("scriptRuntimeUnavailable", "Rhino's Python scripting runtime is unavailable.");
            var printed = new StringBuilder();
            script.Output = text => printed.Append(text);
            script.SetupScriptContext(context.RhinoDocument);
            script.SetVariable("argv", arguments);
            script.SetVariable("archives", archives);
            if (context.ScriptDefinition is not null)
                script.SetVariable("gh", context.ScriptDefinition);
            var previousCapture = RhinoApp.CommandWindowCaptureEnabled;
            RhinoApp.CommandWindowCaptureEnabled = true;
            string[] commandLines;
            bool success;
            Exception? error = null;
            try
            {
                try
                {
                    success = script.ExecuteScript(code);
                }
                catch (Exception exception)
                {
                    success = false;
                    error = exception;
                }
                commandLines = RhinoApp.CapturedCommandWindowStrings(true) ?? Array.Empty<string>();
            }
            finally
            {
                RhinoApp.CommandWindowCaptureEnabled = previousCapture;
            }

            var commandOutput = WithoutEchoedPrints(commandLines, printed.ToString());
            if (commandOutput.Length > 0)
            {
                if (printed.Length > 0 && printed[printed.Length - 1] != '\n')
                    printed.Append('\n');
                printed.Append(string.Join("\n", commandOutput));
            }

            string? traceback = null;
            if (error is not null)
            {
                // Keep the original exception even when the hosted engine cannot
                // format it. Never expose stack frames, imported paths or source.
                try { traceback = script.GetStackTraceFromException(error); }
                catch (Exception) { }
            }
            return Result(success, printed.ToString(), error, traceback);
        });
    }

    internal static Dictionary<string, object?> Result(
        bool success, string output, Exception? error, string? traceback)
    {
        var result = new Dictionary<string, object?> { ["success"] = success, ["output"] = output };
        if (success)
        {
            result["category"] = "completed";
            return result;
        }

        var message = error is null ? "Script execution returned false (no exception raised)."
            : $"{error.GetType().Name}: {error.Message}";
        // IronPython lists the innermost frame first. A printed CPython traceback
        // lists it last. Do not use arbitrary print output when an exception exists.
        foreach (var raw in (error is null ? output : traceback ?? "").Split('\n'))
        {
            var text = raw.Trim();
            var frame = Regex.Match(text, "^File \"<(?:string|script)>\", line (?<line>[0-9]+)(?:,|$)");
            if (!frame.Success && error is not null)
                frame = Regex.Match(text, "^(?:File \"\", line (?<line>[0-9]+)|line (?<line>[0-9]+), in .+, \"<(?:string|script)>\")$");
            if (frame.Success && int.TryParse(frame.Groups["line"].Value, out var line) && line > 0)
            {
                result["line"] = line;
                if (error is not null) break;
            }
            if (error is null && Regex.IsMatch(text, @"^[a-zA-Z_]\w*(?:Error|Exception):"))
                message = text;
        }
        var compilation = Regex.IsMatch(message, "^(SyntaxError|IndentationError|TabError)(Exception)?:");
        // The optional IronPython type ships with Rhino, not the SDK assemblies.
        if (compilation && result.ContainsKey("line")
            && error?.GetType().GetProperty("Column")?.GetValue(error) is int column && column > 0)
            result["column"] = column;
        result["category"] = error is OperationCanceledException ? "cancelled"
            : compilation ? "compilationError" : "runtimeError";
        result["message"] = message;
        return result;
    }

    internal static string[] WithoutEchoedPrints(string[] commandLines, string printOutput)
    {
        var printed = printOutput.Split('\n').Select(line => line.TrimEnd('\r'))
            .Where(line => line.Length > 0).ToArray();
        var remaining = new List<string>(commandLines.Length);
        var next = 0;
        foreach (var line in commandLines)
        {
            if (next < printed.Length && line.TrimEnd('\r', '\n') == printed[next])
            {
                next++;
                continue;
            }

            remaining.Add(line);
        }
        return remaining.ToArray();
    }
}
