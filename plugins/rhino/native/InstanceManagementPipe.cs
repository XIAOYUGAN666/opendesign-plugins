using System.IO.Pipes;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Text.Json;
using System.Threading;
using Rhino;
#if NET8_0_OR_GREATER
using System.Runtime.Versioning;
#endif

namespace RhinoMcpBridge;

// Management stays reachable when the engineering listener is stopped.
// No command text is executed on this channel: the request selects a known action.
#if NET8_0_OR_GREATER
[SupportedOSPlatform("windows")]
#endif
internal sealed class InstanceManagementPipe : IDisposable
{
    private readonly CancellationTokenSource _shutdown = new();
    private NamedPipeServerStream? _activePipe;
    private int _disposed;

    internal void Start() => _ = ServeAsync(_shutdown.Token);

    public void Dispose()
    {
        if (Interlocked.Exchange(ref _disposed, 1) != 0)
            return;
        _shutdown.Cancel();
        Interlocked.Exchange(ref _activePipe, null)?.Dispose();
        _shutdown.Dispose();
    }

    private async Task ServeAsync(CancellationToken cancellationToken)
    {
        while (!cancellationToken.IsCancellationRequested)
        {
            try
            {
                using var pipe = CreatePipe();
                Interlocked.Exchange(ref _activePipe, pipe);
                if (cancellationToken.IsCancellationRequested)
                    return;
                await pipe.WaitForConnectionAsync(cancellationToken).ConfigureAwait(false);
                using var readTimeout = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
                readTimeout.CancelAfter(TimeSpan.FromSeconds(3));
                var request = await BridgeWire.ReadFramePayloadAsync(pipe, BridgeWire.MaxControlFrameSize,
                    readTimeout.Token, allowCleanEof: true).ConfigureAwait(false);
                if (request is null)
                    continue;
                using var document = BridgeWire.ParseStrictJson(request);
                var reply = await RunOnRhinoThread(document.RootElement, cancellationToken).ConfigureAwait(false);
                await BridgeWire.WriteJsonFrameAsync(pipe, reply, BridgeWire.MaxControlFrameSize, cancellationToken).ConfigureAwait(false);
            }
            catch (Exception) when (!cancellationToken.IsCancellationRequested)
            {
                // A stale client, invalid frame or unavailable pipe must not stop the loop.
                try { await Task.Delay(100, cancellationToken).ConfigureAwait(false); }
                catch (OperationCanceledException) { return; }
            }
            catch (Exception) when (cancellationToken.IsCancellationRequested)
            {
                return;
            }
            finally
            {
                Interlocked.Exchange(ref _activePipe, null);
            }
        }
    }

    private static NamedPipeServerStream CreatePipe()
    {
#if NET48
        using var user = WindowsIdentity.GetCurrent();
        var security = new PipeSecurity();
        var sid = user.User ?? throw new InvalidOperationException("Windows user identity unavailable.");
        security.SetAccessRuleProtection(isProtected: true, preserveInheritance: false);
        security.AddAccessRule(new PipeAccessRule(sid, PipeAccessRights.FullControl, AccessControlType.Allow));
        return new NamedPipeServerStream(InstanceStatusFile.ManagementPipe, PipeDirection.InOut, 1,
            PipeTransmissionMode.Byte, PipeOptions.Asynchronous, 65536, 65536, security);
#else
        return new NamedPipeServerStream(InstanceStatusFile.ManagementPipe, PipeDirection.InOut, 1,
            PipeTransmissionMode.Byte, PipeOptions.Asynchronous | PipeOptions.CurrentUserOnly, 65536, 65536);
#endif
    }

    private static Task<object> RunOnRhinoThread(JsonElement request, CancellationToken cancellationToken)
    {
        var completion = new TaskCompletionSource<object>(TaskCreationOptions.RunContinuationsAsynchronously);
        RhinoApp.InvokeOnUiThread(new Action(() =>
        {
            if (cancellationToken.IsCancellationRequested)
            {
                completion.TrySetCanceled();
                return;
            }
            try
            {
                completion.TrySetResult(Execute(request));
            }
            catch (Exception)
            {
                // Leave a disconnected client with an unconfirmed result if execution threw.
                completion.TrySetException(new InvalidOperationException("Bridge operation result is unconfirmed."));
            }
        }));
        return completion.Task;
    }

    private static object Execute(JsonElement request)
    {
        if (request.ValueKind != JsonValueKind.Object ||
            !request.TryGetProperty("protocol", out var protocol) ||
            protocol.ValueKind != JsonValueKind.Number || !protocol.TryGetInt32(out var version) ||
            version != InstanceStatusFile.ManagementProtocol ||
            !request.TryGetProperty("created", out var created) || created.ValueKind != JsonValueKind.String ||
            created.GetString() != InstanceStatusFile.ProcessCreation ||
            !request.TryGetProperty("action", out var action) || action.ValueKind != JsonValueKind.String)
            return InvalidRequest();

        var name = action.GetString()!;
        if (name == "odstart")
        {
            if (request.EnumerateObject().Any(field => field.Name is not ("action" or "port" or "protocol" or "created")))
                return InvalidRequest();
            var port = 0;
            if (request.TryGetProperty("port", out var requested) &&
                (requested.ValueKind != JsonValueKind.Number || !requested.TryGetInt32(out port)))
                return InvalidRequest();
            return BridgeOperations.Execute(new(name, port));
        }
        if (name == "odtest")
            return RunSelfTests(request);
        if (name is ("odstop" or "odstatus" or "odversion") && request.EnumerateObject().Count() == 3)
            return BridgeOperations.Execute(new(name));
        return InvalidRequest();
    }

    private static object RunSelfTests(JsonElement request)
    {
        var visual = false;
        var grasshopper = false;
        var delay = 500;
        foreach (var field in request.EnumerateObject())
        {
            switch (field.Name)
            {
                case "action" or "protocol" or "created":
                    break;
                case "visual" when field.Value.ValueKind is JsonValueKind.True or JsonValueKind.False:
                    visual = field.Value.GetBoolean();
                    break;
                case "grasshopper" when field.Value.ValueKind is JsonValueKind.True or JsonValueKind.False:
                    grasshopper = field.Value.GetBoolean();
                    break;
                case "delay" when field.Value.ValueKind == JsonValueKind.Number && field.Value.TryGetInt32(out delay):
                    break;
                default:
                    return InvalidRequest();
            }
        }

        return BridgeOperations.Execute(new("odtest", Visual: visual, Grasshopper: grasshopper, Delay: delay));
    }

    private static object InvalidRequest() => new { success = false, reason = "invalidParameters", output = "Invalid Rhino management request." };
}
