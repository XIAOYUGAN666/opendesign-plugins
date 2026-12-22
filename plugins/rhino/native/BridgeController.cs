using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using Rhino;
using Rhino.DocObjects;
using Rhino.Geometry;
using RhinoMcpBridge.Functions;
using RhinoMcpBridge.Serializers;

namespace RhinoMcpBridge;

internal static class BridgeIdentity
{
    private const string ProtocolResourceName = "RhinoMcpBridge.contracts.protocol.json";

    private static readonly JsonSerializerOptions CapabilityJsonOptions = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        WriteIndented = false,
    };

    internal static BridgeRegistration CreateRegistration(uint rhinoMajor)
    {
        var assembly = typeof(BridgeIdentity).Assembly;
        var pluginId = assembly.GetCustomAttribute<GuidAttribute>()?.Value
            ?? throw new InvalidDataException("Bridge plug-in identity is unavailable.");
        var version = assembly.GetName().Version
            ?? throw new InvalidDataException("Bridge version is unavailable.");
        if (rhinoMajor != 8)
        {
            throw new InvalidDataException("Bridge requires Rhino 8.");
        }

        return new BridgeRegistration(
            SchemaVersion: 1,
            Kind: "register",
            Protocol: ControlPipeClient.PipeName,
            PluginId: pluginId,
            BridgeVersion: version.ToString(3),
            BridgeContractVersion: 1,
            RhinoMajor: rhinoMajor,
            ConnectorBuildId: ReadConnectorBuildId(),
            ContractDigest: ComputeContractDigest(),
            CapabilityDigest: ComputeCapabilityDigest()
        );
    }

    internal static string ReadConnectorBuildId()
    {
        var identities = typeof(BridgeIdentity)
            .Assembly
            .GetCustomAttributes<AssemblyMetadataAttribute>()
            .Where(attribute => attribute.Key == "RhinoConnectorBuildId")
            .Select(attribute => attribute.Value)
            .ToArray();
        if (identities.Length != 1 || !BridgeWire.IsSha256(identities[0]))
        {
            throw new InvalidDataException("Bridge Connector build identity is unavailable.");
        }

        return identities[0]!;
    }

    internal static string ComputeContractDigest()
    {
        var assembly = typeof(BridgeIdentity).Assembly;
        using var stream = assembly.GetManifestResourceStream(ProtocolResourceName)
            ?? throw new InvalidDataException("Bridge protocol resource is unavailable.");
        using var memory = new MemoryStream();
        stream.CopyTo(memory);
        return "sha256:" + ToLowerHex(SHA256.Create().ComputeHash(memory.ToArray()));
    }

    internal static string ComputeCapabilityDigest(CommandRegistry registry)
    {
        var capabilities = registry.Commands
            .OrderBy(command => command.Name, StringComparer.Ordinal)
            .Select(command => new
            {
                name = command.Name,
                readOnly = command.ReadOnly,
                supportsDryRun = command.SupportsDryRun,
            })
            .ToArray();
        var payload = JsonSerializer.SerializeToUtf8Bytes(capabilities, CapabilityJsonOptions);
        return "sha256:" + ToLowerHex(SHA256.Create().ComputeHash(payload));
    }

    internal static string ComputeCapabilityDigest() =>
        ComputeCapabilityDigest(new CommandRegistry());

    private static string ToLowerHex(byte[] bytes) =>
        string.Concat(bytes.Select(value => value.ToString("x2")));
}

internal enum BridgeControllerState
{
    WaitingForHost,
    Active,
    Stopping,
}

internal sealed class BridgeController : IDisposable
{
    private readonly object _gate = new();
    private readonly BridgeRegistration _registration;
    private readonly string _contractDigest;
    private readonly ControlPipeClient _pipeClient;
    private readonly NativeBridgeCommandExecutor _executor = new();
    private readonly SemaphoreSlim _commandGate = new(1, 1);
    private readonly CancellationTokenSource _shutdown = new();
    private readonly Dictionary<ControlPipeSession, NativeBridgeCommandExecutor.Session> _sessions = new();
    private BridgeServer? _endpoint;
    private BridgePortBinding? _portBinding;
    private DateTimeOffset? _listeningSince;
    private Task? _runTask;
    private BridgeControllerState _state = BridgeControllerState.WaitingForHost;
    private int _stopped;

    internal BridgeController(BridgeRegistration registration, string contractDigest)
        : this(registration, contractDigest, ControlPipeClient.PipeName) { }

    internal BridgeController(BridgeRegistration registration, string contractDigest, string pipeName)
    {
        _pipeClient = new ControlPipeClient(pipeName);
        _registration = registration ?? throw new ArgumentNullException(nameof(registration));
        if (!BridgeWire.IsSha256(contractDigest))
        {
            throw new ArgumentException("Bridge contract identity is invalid.", nameof(contractDigest));
        }

        _contractDigest = contractDigest;
    }

    internal BridgeControllerState State
    {
        get
        {
            lock (_gate)
            {
                return _state;
            }
        }
    }

    internal object[] ClientStatus()
    {
        lock (_gate)
            return _endpoint?.ClientStatus() ?? Array.Empty<object>();
    }

    internal object? ListenerActivity()
    {
        lock (_gate)
            return _endpoint?.ListenerActivity();
    }

    internal (int Port, string Source, DateTimeOffset StartedAt)? ListenerStatus()
    {
        lock (_gate)
            return _portBinding is { } binding && _listeningSince is { } started
                ? (binding.Port, binding.Source, started) : null;
    }

    internal (string Outcome, string? Reason, string Output) StartEndpoint(int port)
    {
        lock (_gate)
        {
            if (_portBinding is { } current)
            {
                if (port != 0 && port != current.Port)
                    return ("unchanged", "portChangeRequiresStop", $"Bridge is listening on port {current.Port}. Run odstop before changing ports.");
                return ("alreadyListening", null, $"Bridge is already listening on port {current.Port}.");
            }

            if (_stopped != 0)
                throw new ObjectDisposedException(nameof(BridgeController));
            BridgePortBinding binding;
            try
            {
                binding = BridgePortSelection.Open(port);
            }
            catch (System.Net.Sockets.SocketException error) when (
                error.SocketErrorCode is System.Net.Sockets.SocketError.AddressAlreadyInUse
                    or System.Net.Sockets.SocketError.AccessDenied)
            {
                return ("unchanged", "portInUse", $"Port {port} is unavailable. Select another port or use 0.");
            }
            var endpoint = new BridgeServer(_commandGate);
            try
            {
                endpoint.StartBound(binding.Listener);
            }
            catch
            {
                endpoint.Dispose();
                binding.Dispose();
                return ("unchanged", "bridgeStartFailed", "Bridge could not initialize its listener.");
            }
            _endpoint = endpoint;
            _portBinding = binding;
            _listeningSince = DateTimeOffset.Now;
            return ("started", null, $"Bridge is listening on 127.0.0.1:{binding.Port}.");
        }
    }

    internal int? StopEndpoint()
    {
        BridgeServer? endpoint;
        ControlPipeSession[] controls;
        int? port;
        lock (_gate)
        {
            endpoint = _endpoint;
            port = _portBinding?.Port;
            controls = _sessions.Keys.ToArray();
            foreach (var session in _sessions.Values)
                session.CloseAsync();
            _sessions.Clear();
            _endpoint = null;
            _portBinding = null;
            _listeningSince = null;
        }

        endpoint?.Dispose();
        foreach (var control in controls)
            control.Dispose();
        _executor.CloseUndoGroups();
        return port;
    }

    internal Task Start()
    {
        lock (_gate)
        {
            if (_runTask is not null)
            {
                return _runTask;
            }

            if (_stopped != 0)
            {
                return Task.CompletedTask;
            }

            _state = BridgeControllerState.WaitingForHost;
            _runTask = Task.Run(RunAsync);
            return _runTask;
        }
    }

    internal void Stop()
    {
        if (Interlocked.Exchange(ref _stopped, 1) != 0)
        {
            return;
        }

        lock (_gate)
            _state = BridgeControllerState.Stopping;

        _shutdown.Cancel();
        StopEndpoint();
    }

    public void Dispose()
    {
        Stop();
        _shutdown.Dispose();
    }

    private async Task RunAsync()
    {
        var cancellationToken = _shutdown.Token;
        try
        {
            while (!cancellationToken.IsCancellationRequested)
            {
                BridgeServer? bridge;
                lock (_gate)
                    bridge = _endpoint;
                if (bridge is null)
                {
                    await Task.Delay(150, cancellationToken).ConfigureAwait(false);
                    continue;
                }

                var control = await _pipeClient.ConnectWithRetryAsync(
                    _registration, _contractDigest, cancellationToken).ConfigureAwait(false);
                _ = ServeConnectorAsync(bridge, control, cancellationToken);
            }
        }
        catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
        {
        }
        finally
        {
            lock (_gate)
                _state = BridgeControllerState.Stopping;
        }
    }

    private async Task ServeConnectorAsync(BridgeServer bridge, ControlPipeSession control,
        CancellationToken cancellationToken)
    {
        NativeBridgeCommandExecutor.Session? session = null;
        try
        {
            lock (_gate)
            {
                if (_stopped != 0 || !ReferenceEquals(_endpoint, bridge))
                    return;

                session = _executor.OpenSession();
                bridge.BindLease(control.Lease, session.ExecuteOwnedAsync, session.ConnectionClosed);
                _sessions.Add(control, session);
                _state = BridgeControllerState.Active;
            }

            await control.ReportReadyAsync(bridge.Port, _registration.CapabilityDigest, "quiescent",
                cancellationToken).ConfigureAwait(false);
            if (await control.ReadReleaseAsync(cancellationToken).ConfigureAwait(false))
            {
                await session.CloseAsync().ConfigureAwait(false);
                await control.ReportReleasedAsync(cancellationToken).ConfigureAwait(false);
            }
        }
        catch (Exception)
        {
            // Closing one control pipe leaves other Rhino connections active.
        }
        finally
        {
            var drain = session?.CloseAsync();
            bridge.RevokeLease(control.Lease);
            control.Dispose();
            lock (_gate)
            {
                _sessions.Remove(control);
                if (_stopped == 0 && _sessions.Count == 0)
                    _state = BridgeControllerState.WaitingForHost;
            }
            if (drain is not null)
                await drain.ConfigureAwait(false);
        }
    }

}

internal sealed class NativeBridgeCommandExecutor
{
    private readonly Action<Action> _schedule;
    private readonly Func<string, string, bool, bool, byte[]>? _executeBody;
    private readonly CommandRegistry _registry = new();
    private readonly CommandExecutionPipeline _pipeline;
    private readonly IActiveDocumentSource _documentSource = new RhinoActiveDocumentSource();
    private readonly UndoGroups _undoGroups = new();

    internal NativeBridgeCommandExecutor() : this(callback => RhinoApp.InvokeOnUiThread(callback), null) { }

    internal NativeBridgeCommandExecutor(
        Action<Action> schedule,
        Func<string, string, bool, bool, byte[]>? executeBody
    )
    {
        _schedule = schedule;
        _executeBody = executeBody;
        _pipeline = new CommandExecutionPipeline(_registry);
    }

    internal void CloseUndoGroups()
    {
        if (_undoGroups.HasOpenGroup)
            _schedule(_undoGroups.Shutdown);
    }

    private readonly object _dispatchGate = new();
    internal Session OpenSession() => new(this);

    internal sealed class Session
    {
        internal readonly NativeBridgeCommandExecutor Owner;
        internal readonly HashSet<Dispatch> Pending = new();
        internal bool HadEnteredCallbacks;
        internal readonly TaskCompletionSource<NativeDispatchDrain> Drain =
            new(TaskCreationOptions.RunContinuationsAsynchronously);
        internal bool Closed;
        internal Session(NativeBridgeCommandExecutor owner) => Owner = owner;

        internal Task<byte[]> ExecuteAsync(
            string commandType, string parametersJson, bool includeDelta, bool includeHealth,
            CancellationToken cancellationToken
        ) => Owner.ExecuteAsync(this, commandType, parametersJson, includeDelta, includeHealth, "", null, cancellationToken);

        internal async Task<byte[]> ExecuteOwnedAsync(
            string commandType, string parametersJson, bool includeDelta, bool includeHealth,
            string commandOwner, BridgeCommandTarget? target, CancellationToken cancellationToken
        )
        {
            try
            {
                return await Owner.ExecuteAsync(this, commandType, parametersJson, includeDelta, includeHealth,
                    commandOwner, target, cancellationToken).ConfigureAwait(false);
            }
            catch (OperationCanceledException)
            {
                Task? drain;
                lock (Owner._dispatchGate)
                    drain = Closed ? Drain.Task : null;
                if (drain is not null)
                    await drain.ConfigureAwait(false);
                throw;
            }
        }

        internal void ConnectionClosed(string owner) =>
            Owner._schedule(() => Owner._undoGroups.ClientDisconnected(owner));

        internal Task<NativeDispatchDrain> CloseAsync()
        {
            lock (Owner._dispatchGate)
            {
                Closed = true;
                foreach (var dispatch in Pending.ToArray())
                {
                    Owner.CancelLocked(this, dispatch, CancellationToken.None);
                }

                CompleteDrainLocked();
                return Drain.Task;
            }
        }

        internal void CompleteDrainLocked()
        {
            if (Closed && Pending.Count == 0 && !Drain.Task.IsCompleted)
            {
                Drain.TrySetResult(new NativeDispatchDrain(HadEnteredCallbacks));
            }
        }
    }

    internal enum DispatchState { Queued, Started, Revoked, Returned }

    internal sealed class Dispatch
    {
        internal DispatchState State;
        internal readonly TaskCompletionSource<byte[]> Completion =
            new(TaskCreationOptions.RunContinuationsAsynchronously);
    }

    private void CancelLocked(Session session, Dispatch dispatch, CancellationToken token)
    {
        if (dispatch.State == DispatchState.Queued)
        {
            dispatch.State = DispatchState.Revoked;
            session.Pending.Remove(dispatch);
        }

        dispatch.Completion.TrySetCanceled(token);
        session.CompleteDrainLocked();
    }

    private Task<byte[]> ExecuteAsync(
        Session session, string commandType, string parametersJson, bool includeDelta, bool includeHealth,
        string commandOwner, BridgeCommandTarget? target, CancellationToken cancellationToken
    )
    {
        var dispatch = new Dispatch();
        lock (_dispatchGate)
        {
            if (session.Closed || cancellationToken.IsCancellationRequested)
            {
                return Task.FromCanceled<byte[]>(new CancellationToken(true));
            }

            session.Pending.Add(dispatch);
        }

        var registration = cancellationToken.Register(() =>
        {
            lock (_dispatchGate)
            {
                CancelLocked(session, dispatch, cancellationToken);
            }
        });
        try
        {
            _schedule(() =>
            {
                lock (_dispatchGate)
                {
                    if (dispatch.State != DispatchState.Queued)
                    {
                        return;
                    }

                    if (session.Closed || cancellationToken.IsCancellationRequested)
                    {
                        CancelLocked(session, dispatch, cancellationToken);
                        return;
                    }

                    dispatch.State = DispatchState.Started;
                    session.HadEnteredCallbacks = true;
                }

                try
                {
                    ExecuteOnRhinoUiThread(commandType, parametersJson, includeDelta, includeHealth,
                        commandOwner, target, cancellationToken, dispatch.Completion);
                }
                finally
                {
                    lock (_dispatchGate)
                    {
                        dispatch.State = DispatchState.Returned;
                        session.Pending.Remove(dispatch);
                        session.CompleteDrainLocked();
                    }
                }
            });
        }
        catch (Exception)
        {
            lock (_dispatchGate)
            {
                // A scheduler may have entered the callback before throwing. Only a queued
                // callback can be revoked here; an entered callback owns its finally release.
                if (dispatch.State == DispatchState.Queued)
                {
                    dispatch.State = DispatchState.Revoked;
                    session.Pending.Remove(dispatch);
                }

                dispatch.Completion.TrySetException(
                    new NativeCommandException("nativeCommandFailed", "Rhino could not complete the command."));
                session.CompleteDrainLocked();
            }
        }

        return AwaitAndDisposeAsync(dispatch.Completion.Task, registration);
    }

    private void ExecuteOnRhinoUiThread(
        string commandType,
        string parametersJson,
        bool includeDelta,
        bool includeHealth,
        string commandOwner,
        BridgeCommandTarget? target,
        CancellationToken cancellationToken,
        TaskCompletionSource<byte[]> completion
    )
    {
        try
        {
            if (_executeBody is not null)
            {
                completion.TrySetResult(_executeBody(commandType, parametersJson, includeDelta, includeHealth));
                return;
            }

            var parameterBytes = System.Text.Encoding.UTF8.GetBytes(parametersJson);
            using var parameterDocument = BridgeWire.ParseStrictJson(parameterBytes);
            var context = RequestContextFactory.Capture(
                _documentSource,
                Guid.NewGuid().ToString("N"),
                CancellationToken.None
            ) with { CommandOwner = commandOwner, UndoGroupService = _undoGroups };
            var command = _registry.Get(commandType);
            if (target is null)
                throw new NativeCommandException("rhinoDocumentRequired", "Read get_context and supply the selected target.");
            target.Validate(context.RhinoDocument.RuntimeSerialNumber, context.GrasshopperDocument?.DocumentID,
                commandType, command.ReadOnly, InstanceStatusFile.Identity, context.RhinoDocument.IsReadOnly);
            context = context with
            {
                InUndoGroup = _undoGroups.PrepareCommand(context, commandType, command.ReadOnly),
                ScriptDefinition = target.GrasshopperDocumentId.HasValue ? context.GrasshopperDocument : null,
            };
            HashSet<Guid>? before = null;
            if (!command.ReadOnly && (includeDelta || includeHealth))
            {
                before = SnapshotIds(context);
            }

            object? result = null;
            try
            {
                result = _pipeline.Execute(commandType, context, parameterDocument.RootElement);
            }
            finally
            {
                _undoGroups.FinishCommand(context, !command.ReadOnly
                    && commandType is not ("begin_undo_group" or "end_undo_group"), result);
            }
            if (before is not null && result is IDictionary<string, object?> resultObject)
            {
                var after = SnapshotIds(context);
                if (includeDelta)
                {
                    resultObject["_delta"] = BridgePerception.BuildDelta(before, after);
                }

                if (includeHealth)
                {
                    resultObject["_health"] = BridgePerception.BuildHealth(
                        BridgePerception.CaptureHealth(context.RhinoDocument, before, after)
                    );
                }
            }

            completion.TrySetResult(Serializer.Serialize(result));
        }
        catch (NativeCommandException exception)
        {
            completion.TrySetException(exception);
        }
        catch (OperationCanceledException)
        {
            completion.TrySetCanceled(cancellationToken);
        }
        catch (Exception)
        {
            completion.TrySetException(
                new NativeCommandException("nativeCommandFailed", "Rhino could not complete the command.")
            );
        }
    }

    private static HashSet<Guid> SnapshotIds(RequestContext context) =>
        context.RhinoDocument.Objects.GetObjectList(ProfileTools.InventorySettings()).Select(item => item.Id).ToHashSet();

    private static async Task<byte[]> AwaitAndDisposeAsync(
        Task<byte[]> task,
        CancellationTokenRegistration registration
    )
    {
        try
        {
            return await task.ConfigureAwait(false);
        }
        finally
        {
            registration.Dispose();
        }
    }
}

// Records only UI callback entry, never external/deferred engineering side-effect completion.
internal sealed record NativeDispatchDrain(bool HadEnteredCallbacks);

internal sealed record GeometryHealthSnapshot(Guid Id, bool IsValid, string ValidityLog);

internal static class BridgePerception
{
    internal const int DetailCap = 50;

    internal static GeometryHealthSnapshot[] CaptureHealth(
        RhinoDoc document,
        HashSet<Guid> before,
        HashSet<Guid> after
    ) => after
        .Except(before)
        .Select(id => document.Objects.FindId(id))
        .Where(item => item is not null)
        .Select(item =>
        {
            var isValid = item!.Geometry.IsValidWithLog(out var log);
            return new GeometryHealthSnapshot(item.Id, isValid, log ?? string.Empty);
        })
        .ToArray();

    internal static Dictionary<string, object?> BuildDelta(
        IEnumerable<Guid> before,
        IEnumerable<Guid> after
    )
    {
        var beforeSet = before.ToHashSet();
        var afterSet = after.ToHashSet();
        var created = afterSet.Except(beforeSet).OrderBy(id => id.ToString("D"), StringComparer.Ordinal).ToArray();
        var deleted = beforeSet.Except(afterSet).OrderBy(id => id.ToString("D"), StringComparer.Ordinal).ToArray();
        var result = new Dictionary<string, object?>
        {
            ["created_count"] = created.Length,
            ["deleted_count"] = deleted.Length,
            ["count_before"] = beforeSet.Count,
            ["count_after"] = afterSet.Count,
            ["truncated"] = created.Length > DetailCap || deleted.Length > DetailCap,
        };

        if (created.Length <= DetailCap)
        {
            result["created_ids"] = created.Select(id => id.ToString("D")).ToArray();
        }

        if (deleted.Length <= DetailCap)
        {
            result["deleted_ids"] = deleted.Select(id => id.ToString("D")).ToArray();
        }

        return result;
    }

    internal static Dictionary<string, object?> BuildHealth(IEnumerable<GeometryHealthSnapshot> snapshots)
    {
        var created = snapshots.ToArray();
        var invalid = created.Where(snapshot => !snapshot.IsValid).ToArray();
        return new Dictionary<string, object?>
        {
            ["checked_count"] = created.Length,
            ["invalid_count"] = invalid.Length,
            ["issues"] = invalid
                .Take(DetailCap)
                .Select(snapshot => new Dictionary<string, object?>
                {
                    ["id"] = snapshot.Id.ToString("D"),
                    ["reason"] = snapshot.ValidityLog,
                })
                .ToArray(),
            ["truncated"] = invalid.Length > DetailCap,
        };
    }
}
