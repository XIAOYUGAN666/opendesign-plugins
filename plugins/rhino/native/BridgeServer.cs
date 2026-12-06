using System.Net;
using System.Net.Sockets;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;

namespace RhinoMcpBridge;

internal sealed class BridgeServer : IDisposable
{
    private static readonly HashSet<string> ProbeFields = new(StringComparer.Ordinal) { "type", "nonce" };
    private static readonly HashSet<string> AuthenticationFields = new(StringComparer.Ordinal)
    {
        "type",
        "generation",
        "token",
        "connectorBuildId",
        "contractDigest",
    };

    private static readonly HashSet<string> CommandFields = new(StringComparer.Ordinal)
    {
        "type",
        "params",
        "include_delta",
        "include_health",
        "session",
        "target",
        "request_id",
    };

    private readonly object _gate = new();
    private readonly SemaphoreSlim _commandGate;
    private sealed record LeaseBinding(
        BridgeLease Lease,
        Func<string, string, bool, bool, string, BridgeCommandTarget?, CancellationToken, Task<byte[]>> Execute,
        Action<string>? Disconnected
    )
    {
        internal (Guid Request, byte[] Reply)? LastReply;
    }

    private readonly CancellationTokenSource _shutdown = new();
    private readonly Dictionary<ulong, LeaseBinding> _bindings = new();
    private TcpListener? _listener;
    private readonly Dictionary<TcpClient, LeaseBinding?> _clients = new();
    private readonly Dictionary<TcpClient, ClientActivity> _clientActivity = new();
    private readonly ClientActivity _listenerActivity = new();
    private sealed class ClientActivity
    {
        internal DateTimeOffset ConnectedAt { get; } = DateTimeOffset.Now;
        internal DateTimeOffset? LastCommandAt { get; set; }
        internal string? LastCommand { get; set; }
        internal int CommandCount { get; set; }
    }

    internal object[] ClientStatus()
    {
        lock (_gate)
            return _clientActivity.Values.Select(item => (object)new
            {
                connectedAt = item.ConnectedAt,
                lastCommandAt = item.LastCommandAt,
                lastCommand = item.LastCommand,
                commandCount = item.CommandCount,
            }).ToArray();
    }

    internal object ListenerActivity()
    {
        lock (_gate)
            return new
            {
                connectedAt = _listenerActivity.ConnectedAt,
                lastCommandAt = _listenerActivity.LastCommandAt,
                lastCommand = _listenerActivity.LastCommand,
                commandCount = _listenerActivity.CommandCount,
            };
    }
    private Task? _acceptTask;
    private int _started;
    private int _disposed;

    internal BridgeServer() : this(new SemaphoreSlim(1, 1)) { }

    internal BridgeServer(SemaphoreSlim commandGate) => _commandGate = commandGate;

    public BridgeServer(
        BridgeLease lease,
        Func<string, string, bool, bool, CancellationToken, Task<byte[]>> executor
    ) : this(lease, (type, parameters, delta, health, _, token) => executor(type, parameters, delta, health, token), null)
    {
    }

    public BridgeServer(
        BridgeLease lease,
        Func<string, string, bool, bool, string, CancellationToken, Task<byte[]>> executor,
        Action<string>? connectionClosed
    ) : this()
    {
        BindLease(lease, (type, parameters, delta, health, owner, _, token) =>
            executor(type, parameters, delta, health, owner, token), connectionClosed);
    }

    internal void BindLease(
        BridgeLease lease, Func<string, string, bool, bool, string, BridgeCommandTarget?, CancellationToken, Task<byte[]>> executor,
        Action<string>? connectionClosed
    )
    {
        if (lease is null) throw new ArgumentNullException(nameof(lease));
        if (executor is null) throw new ArgumentNullException(nameof(executor));
        if (
            lease.Generation == 0
            || !BridgeWire.IsOpaqueToken(lease.Token)
            || !BridgeWire.IsSha256(lease.ConnectorBuildId)
            || !BridgeWire.IsSha256(lease.ContractDigest)
        )
        {
            throw new ArgumentException("Bridge lease identity is invalid.", nameof(lease));
        }
        lock (_gate)
        {
            if (_disposed != 0) throw new ObjectDisposedException(nameof(BridgeServer));
            _bindings.Add(lease.Generation, new LeaseBinding(lease, executor, connectionClosed));
        }
    }

    internal void RevokeLease(BridgeLease lease)
    {
        TcpClient[] clients;
        lock (_gate)
        {
            if (!_bindings.TryGetValue(lease.Generation, out var binding) || !ReferenceEquals(binding.Lease, lease))
                return;
            _bindings.Remove(lease.Generation);
            clients = _clients.Where(entry => ReferenceEquals(entry.Value, binding)).Select(entry => entry.Key).ToArray();
            foreach (var client in clients)
            {
                _clients.Remove(client);
                _clientActivity.Remove(client);
            }
        }
        CloseClients(clients);
    }

    public int Port { get; private set; }

    public void Start()
    {
        var listener = new TcpListener(IPAddress.Loopback, 0);
        listener.Start();
        StartBound(listener);
    }

    internal void StartBound(TcpListener listener)
    {
        try
        {
            if (Interlocked.CompareExchange(ref _started, 1, 0) != 0)
                throw new InvalidOperationException("Bridge listener has already been started.");
            if (Volatile.Read(ref _disposed) != 0)
                throw new ObjectDisposedException(nameof(BridgeServer));

            _listener = listener;
            Port = ((IPEndPoint)listener.LocalEndpoint).Port;
            _acceptTask = AcceptLoopAsync(listener, _shutdown.Token);
        }
        catch
        {
            listener.Stop();
            throw;
        }
    }

    public void Dispose()
    {
        if (Interlocked.Exchange(ref _disposed, 1) != 0)
        {
            return;
        }


        _shutdown.Cancel();
        try
        {
            Interlocked.Exchange(ref _listener, null)?.Stop();
        }
        catch (SocketException)
        {
            // The listener is already closed.
        }

        TcpClient[] clients;
        lock (_gate)
        {
            _bindings.Clear();
            clients = _clients.Keys.ToArray();
            _clients.Clear();
            _clientActivity.Clear();
        }
        CloseClients(clients);
        _shutdown.Dispose();
    }

    private static void CloseClients(IEnumerable<TcpClient> clients)
    {
        foreach (var client in clients)
        {
            try { client.Close(); }
            catch (SocketException) { }
        }
    }

    private async Task AcceptLoopAsync(TcpListener listener, CancellationToken cancellationToken)
    {
        while (!cancellationToken.IsCancellationRequested)
        {
            TcpClient client;
            try
            {
                client = await listener.AcceptTcpClientAsync().ConfigureAwait(false);
            }
            catch (ObjectDisposedException) when (cancellationToken.IsCancellationRequested)
            {
                return;
            }
            catch (SocketException) when (cancellationToken.IsCancellationRequested)
            {
                return;
            }
            catch (InvalidOperationException) when (cancellationToken.IsCancellationRequested)
            {
                return;
            }

            client.NoDelay = true;
            lock (_gate)
            {
                if (cancellationToken.IsCancellationRequested || Volatile.Read(ref _disposed) != 0)
                {
                    client.Close();
                    return;
                }

                _clients.Add(client, null);
            }

            _ = Task.Run(() => HandleConnectorAsync(client, cancellationToken));
        }
    }

    private async Task HandleConnectorAsync(TcpClient client, CancellationToken cancellationToken)
    {
        var connectionOwner = "connection:" + Guid.NewGuid().ToString("N");
        LeaseBinding? binding = null;
        var activity = new ClientActivity();
        try
        {
            using (client)
            using (var stream = client.GetStream())
            {
                byte[]? firstPayload;
                using (var authenticationTimeout = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken))
                {
                    authenticationTimeout.CancelAfter(TimeSpan.FromSeconds(2));
                    firstPayload = await BridgeWire.ReadFramePayloadAsync(
                        stream, BridgeWire.MaxBridgeFrameSize, authenticationTimeout.Token, allowCleanEof: true
                    ).ConfigureAwait(false);
                }
                if (firstPayload is not null)
                {
                    lock (_gate)
                    {
                        binding = Authenticate(firstPayload);
                        if (binding is not null && _clients.ContainsKey(client))
                        {
                            _clients[client] = binding;
                            _clientActivity.Add(client, activity);
                        }
                        else
                        {
                            binding = null;
                        }
                    }
                }
                if (binding is null)
                {
                    await WriteAuthenticationRejectedAsync(stream, cancellationToken).ConfigureAwait(false);
                    return;
                }

                var lease = binding.Lease;
                await BridgeWire.WriteJsonFrameAsync(
                    stream,
                    new
                    {
                        type = "authenticated",
                        generation = lease.Generation,
                        connectorBuildId = lease.ConnectorBuildId,
                        contractDigest = lease.ContractDigest,
                    },
                    BridgeWire.MaxBridgeFrameSize,
                    cancellationToken
                ).ConfigureAwait(false);

                while (!cancellationToken.IsCancellationRequested)
                {
                    var payload = await BridgeWire.ReadFramePayloadAsync(
                        stream,
                        BridgeWire.MaxBridgeFrameSize,
                        cancellationToken,
                        allowCleanEof: true
                    ).ConfigureAwait(false);
                    if (payload is null)
                    {
                        return;
                    }

                    using var document = BridgeWire.ParseStrictJson(payload);
                    var root = document.RootElement;
                    if (TryParseConnectionProbe(root, out var nonce))
                    {
                        await BridgeWire.WriteJsonFrameAsync(
                            stream,
                            new { type = "connectionProbeAck", nonce },
                            BridgeWire.MaxBridgeFrameSize,
                            cancellationToken
                        ).ConfigureAwait(false);
                        continue;
                    }

                    if (TryParseRecovery(root, out var recoveredId))
                    {
                        byte[] reply;
                        await _commandGate.WaitAsync(cancellationToken).ConfigureAwait(false);
                        try
                        {
                            lock (_gate)
                                if (!_clients.ContainsKey(client))
                                    return;
                            reply = binding.LastReply is { } receipt && receipt.Request == recoveredId
                                ? receipt.Reply
                                : BridgeWire.Serialize(new { type = "lastCommandResult", found = false });
                        }
                        finally
                        {
                            _commandGate.Release();
                        }
                        await BridgeWire.WriteFramePayloadAsync(stream, reply, BridgeWire.MaxBridgeFrameSize,
                            cancellationToken).ConfigureAwait(false);
                        continue;
                    }
                    if (!TryParseCommand(root, out var commandType, out var parametersJson, out var includeDelta,
                        out var includeHealth, out var logicalSession, out var target, out var requestId))
                    {
                        await BridgeWire.WriteJsonFrameAsync(
                            stream,
                            new { status = "error", message = "Invalid command envelope." },
                            BridgeWire.MaxBridgeFrameSize,
                            cancellationToken
                        ).ConfigureAwait(false);
                        continue;
                    }

                    byte[] response;
                    await _commandGate.WaitAsync(cancellationToken).ConfigureAwait(false);
                    try
                    {
                        lock (_gate)
                        {
                            if (!_clients.ContainsKey(client))
                                return;
                            activity.LastCommand = commandType;
                            activity.LastCommandAt = DateTimeOffset.Now;
                            activity.CommandCount++;
                            _listenerActivity.LastCommand = activity.LastCommand;
                            _listenerActivity.LastCommandAt = activity.LastCommandAt;
                            _listenerActivity.CommandCount++;
                        }
                        response = await ExecuteCommandAsync(binding, commandType, parametersJson, includeDelta,
                            includeHealth, logicalSession is null ? connectionOwner : "session:" + logicalSession,
                            target, cancellationToken).ConfigureAwait(false);
                        if (requestId is Guid id)
                            binding.LastReply = (id, response);
                    }
                    finally
                    {
                        _commandGate.Release();
                    }

                    await BridgeWire.WriteFramePayloadAsync(
                        stream,
                        response,
                        BridgeWire.MaxBridgeFrameSize,
                        cancellationToken
                    ).ConfigureAwait(false);
                }
            }
        }
        catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
        {
            // Lease revocation or plug-in shutdown closes the in-flight socket.
        }
        catch (Exception)
        {
            // A malformed or disconnected peer is isolated to this connection.
        }
        finally
        {
            lock (_gate)
            {
                _clients.Remove(client);
                _clientActivity.Remove(client);
            }
            binding?.Disconnected?.Invoke(connectionOwner);
        }
    }

    private static async Task<byte[]> ExecuteCommandAsync(LeaseBinding binding, string commandType,
        string parametersJson, bool includeDelta, bool includeHealth, string owner,
        BridgeCommandTarget? target, CancellationToken cancellationToken)
    {
        try
        {
            var result = await binding.Execute(commandType, parametersJson, includeDelta, includeHealth,
                owner, target, cancellationToken).ConfigureAwait(false);
            using var document = BridgeWire.ParseStrictJson(result);
            return BridgeWire.Serialize(new { status = "success", result = document.RootElement });
        }
        catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
        {
            throw;
        }
        catch (NativeCommandException exception)
        {
            return BridgeWire.Serialize(new { status = "error", message = exception.SafeMessage, category = exception.Category });
        }
        catch (Exception)
        {
            return BridgeWire.Serialize(new { status = "error", message = "Rhino could not complete the command." });
        }
    }

    private static bool TryParseRecovery(JsonElement root, out Guid requestId)
    {
        requestId = default;
        return root.ValueKind == JsonValueKind.Object && root.EnumerateObject().Count() == 2
            && root.TryGetProperty("type", out var kind) && kind.ValueKind == JsonValueKind.String
            && kind.GetString() == "lastCommandResult" && root.TryGetProperty("request_id", out var request)
            && request.ValueKind == JsonValueKind.String && Guid.TryParseExact(request.GetString(), "N", out requestId);
    }

    private LeaseBinding? Authenticate(byte[] payload)
    {
        using var document = BridgeWire.ParseStrictJson(payload);
        var root = document.RootElement;
        if (!HasExactFields(root, AuthenticationFields))
        {
            return null;
        }

        if (
            root.GetProperty("type").GetString() != "authenticate"
            || !root.GetProperty("generation").TryGetUInt64(out var generation)
            || !_bindings.TryGetValue(generation, out var binding)
        )
        {
            return null;
        }

        var currentLease = binding.Lease;
        var token = root.GetProperty("token").GetString();
        var connectorBuildId = root.GetProperty("connectorBuildId").GetString();
        var contractDigest = root.GetProperty("contractDigest").GetString();
        if (
            !FixedTimeEquals(token, currentLease.Token)
            || !string.Equals(connectorBuildId, currentLease.ConnectorBuildId, StringComparison.Ordinal)
            || !string.Equals(contractDigest, currentLease.ContractDigest, StringComparison.Ordinal)
        )
        {
            return null;
        }

        return binding;
    }

    private static bool TryParseConnectionProbe(JsonElement root, out string nonce)
    {
        nonce = string.Empty;
        if (!HasExactFields(root, ProbeFields)
            || root.GetProperty("type").ValueKind != JsonValueKind.String
            || root.GetProperty("type").GetString() != "connectionProbe"
            || root.GetProperty("nonce").ValueKind != JsonValueKind.String)
        {
            return false;
        }
        var value = root.GetProperty("nonce").GetString();
        if (value is null || value.Length != 32 || value.Any(c => !((c >= '0' && c <= '9') || (c >= 'a' && c <= 'f'))))
        {
            return false;
        }
        nonce = value;
        return true;
    }

    private static bool TryParseCommand(
        JsonElement root,
        out string commandType,
        out string parametersJson,
        out bool includeDelta,
        out bool includeHealth,
        out string? logicalSession,
        out BridgeCommandTarget? target,
        out Guid? requestId
    )
    {
        logicalSession = null;
        commandType = string.Empty;
        parametersJson = string.Empty;
        includeDelta = false;
        includeHealth = false;
        target = null;
        requestId = null;

        if (root.ValueKind != JsonValueKind.Object)
        {
            return false;
        }

        var propertyNames = root.EnumerateObject().Select(property => property.Name).ToArray();
        if (
            propertyNames.Distinct(StringComparer.Ordinal).Count() != propertyNames.Length
            || propertyNames.Any(name => !CommandFields.Contains(name))
            || !propertyNames.Contains("type", StringComparer.Ordinal)
            || !propertyNames.Contains("params", StringComparer.Ordinal)
        )
        {
            return false;
        }

        var typeElement = root.GetProperty("type");
        var parametersElement = root.GetProperty("params");
        if (typeElement.ValueKind != JsonValueKind.String || parametersElement.ValueKind != JsonValueKind.Object)
        {
            return false;
        }
        if (root.TryGetProperty("request_id", out var request))
        {
            if (request.ValueKind != JsonValueKind.String || !Guid.TryParseExact(request.GetString(), "N", out var id))
                return false;
            requestId = id;
        }
        if (root.TryGetProperty("target", out var targetElement)
            ? !TryParseTarget(targetElement, out target)
            : requestId is null)
            return false;

        foreach (var flagName in new[] { "include_delta", "include_health" })
        {
            if (root.TryGetProperty(flagName, out var flag) && flag.ValueKind is not (JsonValueKind.True or JsonValueKind.False))
            {
                return false;
            }
        }

        if (root.TryGetProperty("session", out var session))
        {
            if (session.ValueKind != JsonValueKind.String || !Guid.TryParseExact(session.GetString(), "N", out var id))
                return false;
            logicalSession = id.ToString("N");
        }

        commandType = typeElement.GetString()!;
        parametersJson = parametersElement.GetRawText();
        includeDelta = root.TryGetProperty("include_delta", out var includeDeltaElement)
            && includeDeltaElement.GetBoolean();
        includeHealth = root.TryGetProperty("include_health", out var includeHealthElement)
            && includeHealthElement.GetBoolean();
        return !string.IsNullOrWhiteSpace(commandType);
    }

    private static bool TryParseTarget(JsonElement value, out BridgeCommandTarget? target)
    {
        target = null;
        if (value.ValueKind != JsonValueKind.Object ||
            value.EnumerateObject().Any(field => field.Name is not ("instance_id" or "rhino_document_id" or "gh_document_id")) ||
            !value.TryGetProperty("instance_id", out var instance) || instance.ValueKind != JsonValueKind.String)
            return false;
        var identity = instance.GetString()!;
        if (identity.Length != 67 || !identity.StartsWith("si_", StringComparison.Ordinal) ||
            !identity.Skip(3).All(character => character is (>= '0' and <= '9') or (>= 'a' and <= 'f')))
            return false;

        uint? rhino = null;
        if (value.TryGetProperty("rhino_document_id", out var rhinoValue))
        {
            if (rhinoValue.ValueKind != JsonValueKind.Number || !rhinoValue.TryGetUInt32(out var serial) || serial == 0)
                return false;
            rhino = serial;
        }
        Guid? gh = null;
        if (value.TryGetProperty("gh_document_id", out var ghValue))
        {
            if (ghValue.ValueKind != JsonValueKind.String || !Guid.TryParseExact(ghValue.GetString(), "D", out var id))
                return false;
            gh = id;
        }
        target = new BridgeCommandTarget(identity, rhino, gh);
        return true;
    }

    private static bool HasExactFields(JsonElement value, HashSet<string> expected)
    {
        if (value.ValueKind != JsonValueKind.Object)
        {
            return false;
        }

        var names = value.EnumerateObject().Select(property => property.Name).ToArray();
        return names.Length == expected.Count
            && names.Distinct(StringComparer.Ordinal).Count() == names.Length
            && names.All(expected.Contains);
    }

    private static bool FixedTimeEquals(string? left, string? right)
    {
        if (left is null || right is null)
        {
            return false;
        }

        var difference = left.Length ^ right.Length;
        var length = Math.Max(left.Length, right.Length);
        for (var index = 0; index < length; index++)
        {
            var leftCharacter = index < left.Length ? left[index] : '\0';
            var rightCharacter = index < right.Length ? right[index] : '\0';
            difference |= leftCharacter ^ rightCharacter;
        }

        return difference == 0;
    }

    private static Task WriteAuthenticationRejectedAsync(Stream stream, CancellationToken cancellationToken) =>
        BridgeWire.WriteJsonFrameAsync(
            stream,
            new { type = "authenticationRejected" },
            BridgeWire.MaxBridgeFrameSize,
            cancellationToken
        );
}
