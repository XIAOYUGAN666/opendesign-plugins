using Rhino;
using Rhino.Commands;
using RhinoMcpBridge.Commands;

namespace RhinoMcpBridge;

internal sealed record BridgeOperationRequest(
    string Action, int Port = 0, bool Visual = false, bool Grasshopper = false, int Delay = 500
);

internal sealed record BridgeOperationResult(
    string Action, bool Success, string Status, int? Port, string BridgeVersion,
    string Outcome, string? Reason, string Output, BridgeSelfTestSummary? Tests = null
);

internal sealed record BridgeSelfTestSummary(int Passed, int Failed);

#if NET8_0_OR_GREATER
[System.Runtime.Versioning.SupportedOSPlatform("windows")]
#endif
internal static class BridgeOperations
{
    internal static BridgeOperationResult Execute(BridgeOperationRequest request, RhinoDoc? document = null)
    {
        var plugin = RhinoMcpBridgePlugin.Instance;
        var result = Apply(plugin?.Controller, request, document);
        if (request.Action is "odstart" or "odstop")
            plugin?.RefreshStatus();
        return result;
    }

    internal static BridgeOperationResult Apply(
        BridgeController? controller, BridgeOperationRequest request, RhinoDoc? document
    )
    {
        var version = typeof(BridgeOperations).Assembly.GetName().Version!.ToString(3);
        BridgeOperationResult ResultFor(string outcome, string output, string? reason = null,
            BridgeSelfTestSummary? tests = null)
        {
            var port = controller?.ListenerStatus()?.Port;
            var count = controller?.ClientStatus().Length ?? 0;
            var status = controller is null ? "notLoaded" :
                port is null ? "stopped" : count == 0 ? "listening" : "connected";
            return new(request.Action, reason is null, status, port, version, outcome, reason, output, tests);
        }

        if (controller is null)
            return ResultFor("unchanged", "OpenDesign Bridge is not loaded.", "bridgeNotLoaded");
        switch (request.Action)
        {
            case "odstart":
                if (request.Port is < 0 or > 65535)
                    return ResultFor("unchanged", "Port must be between 0 and 65535.", "invalidParameters");
                var start = controller.StartEndpoint(request.Port);
                return ResultFor(start.Outcome, start.Output, start.Reason);
            case "odstop":
                var previous = controller.StopEndpoint();
                return previous is null
                    ? ResultFor("alreadyStopped", "Bridge is already stopped.")
                    : ResultFor("stopped", $"Bridge on port {previous} stopped.");
            case "odstatus":
                var actual = controller.ListenerStatus();
                return ResultFor("status", actual is null ? "Bridge is stopped." :
                    $"Bridge is listening on port {actual.Value.Port}. Connected clients: {controller.ClientStatus().Length}.");
            case "odversion":
                return ResultFor("version", $"OpenDesign Bridge {version}");
            case "odtest":
                if (request.Delay is < 0 or > 5000)
                    return ResultFor("unchanged", "Delay must be between 0 and 5000 milliseconds.", "invalidParameters");
                document ??= RhinoActiveDocumentSource.CaptureRhinoDocument();
                if (document is null)
                    return ResultFor("unchanged", "There is no active Rhino document.", "noActiveDocument");
                if (document.UndoRecordingIsActive)
                    return ResultFor("unchanged", "Finish the active Rhino command or undo group before running native self-tests.",
                        "rhinoBusy");
                var output = new List<string>();
                var tests = MCPTestCommand.RunTests(document, request.Visual, request.Grasshopper, request.Delay, output.Add);
                return ResultFor("tested", string.Join("\n", output), tests.Failed == 0 ? null : "nativeTestsFailed", tests);
            default:
                return ResultFor("unchanged", "Unknown OpenDesign Bridge operation.", "invalidParameters");
        }
    }

    internal static Result Print(BridgeOperationRequest request, RhinoDoc document)
    {
        var result = Execute(request, document);
        RhinoApp.WriteLine(result.Output);
        return result.Success ? Result.Success : Result.Failure;
    }
}
