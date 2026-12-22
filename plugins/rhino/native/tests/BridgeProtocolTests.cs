using System.Net.Sockets;
using System.Text;
using System.Text.Json;
using Xunit;

namespace RhinoMcpBridge.Tests;

public sealed class BridgeProtocolTests
{
    private const string InstanceIdentity = "si_0000000000000000000000000000000000000000000000000000000000000000";
    [Fact]
    public async Task Listener_binds_ipv4_loopback_on_port_zero_and_only_reports_port_after_bind()
    {
        using var native = NativeTestAssembly.Load();
        using var server = (IDisposable)CreateServer(native);
        Assert.Equal(0, Convert.ToInt32(BridgeTestSupport.Property(server, "Port")));

        BridgeTestSupport.Invoke(server, "Start");
        var port = Convert.ToInt32(BridgeTestSupport.Property(server, "Port"));

        Assert.InRange(port, 1, 65535);
        using var client = await BridgeTestSupport.ConnectLoopbackAsync(port);
    }

    [Fact]
    public async Task Authentication_must_be_the_first_frame_before_any_command()
    {
        using var native = NativeTestAssembly.Load();
        var dispatchCount = 0;
        using var server = (IDisposable)CreateServer(
            native,
            () => Interlocked.Increment(ref dispatchCount)
        );
        BridgeTestSupport.Invoke(server, "Start");
        using var client = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        await BridgeTestSupport.WriteFrameAsync(
            client.GetStream(),
            """{"type":"get_document_summary","params":{}}"""
        );

        using var response = await ReadWithTimeoutAsync(client.GetStream());

        Assert.NotNull(response);
        Assert.Equal("authenticationRejected", response!.RootElement.GetProperty("type").GetString());
        Assert.Equal(0, Volatile.Read(ref dispatchCount));
    }

    [Theory]
    [InlineData("zero")]
    [InlineData("oversized")]
    [InlineData("invalid-utf8")]
    [InlineData("invalid-json")]
    public async Task Invalid_frame_sizes_utf8_and_json_are_rejected(string frameKind)
    {
        using var native = NativeTestAssembly.Load();
        var dispatchCount = 0;
        using var server = (IDisposable)CreateServer(
            native,
            () => Interlocked.Increment(ref dispatchCount)
        );
        BridgeTestSupport.Invoke(server, "Start");
        using var client = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        var stream = client.GetStream();
        switch (frameKind)
        {
            case "zero":
                await stream.WriteAsync(
                    new byte[] { 0, 0, 0, 0 },
                    0,
                    4,
                    TestContext.Current.CancellationToken
                );
                break;
            case "oversized":
                await stream.WriteAsync(
                    new byte[] { 4, 0, 0, 1 },
                    0,
                    4,
                    TestContext.Current.CancellationToken
                );
                break;
            case "invalid-utf8":
                await BridgeTestSupport.WriteRawFrameAsync(stream, new byte[] { 0xFF });
                break;
            case "invalid-json":
                await BridgeTestSupport.WriteRawFrameAsync(stream, Encoding.UTF8.GetBytes("{"));
                break;
        }

        using var response = await ReadWithTimeoutAsync(stream);

        Assert.Null(response);
        Assert.Equal(0, Volatile.Read(ref dispatchCount));
    }

    [Theory]
    [InlineData("generation")]
    [InlineData("token")]
    [InlineData("connectorBuildId")]
    [InlineData("contractDigest")]
    public async Task Stale_or_mismatched_bridge_authentication_is_rejected_without_details(string field)
    {
        using var native = NativeTestAssembly.Load();
        using var server = (IDisposable)CreateServer(native);
        BridgeTestSupport.Invoke(server, "Start");
        using var client = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        var auth = field switch
        {
            "generation" => BridgeTestSupport.AuthenticationJson(generation: 2),
            "token" => BridgeTestSupport.AuthenticationJson(token: "wrong-bridge-token-0123456789"),
            "connectorBuildId" => BridgeTestSupport.AuthenticationJson(connectorBuildId: "sha256:1111111111111111111111111111111111111111111111111111111111111111"),
            _ => BridgeTestSupport.AuthenticationJson(contractDigest: "sha256:1111111111111111111111111111111111111111111111111111111111111111"),
        };
        await BridgeTestSupport.WriteFrameAsync(client.GetStream(), auth);

        using var response = await ReadWithTimeoutAsync(client.GetStream());

        Assert.NotNull(response);
        Assert.Equal(new[] { "type" }, response!.RootElement.EnumerateObject().Select(property => property.Name));
        Assert.Equal("authenticationRejected", response.RootElement.GetProperty("type").GetString());
    }

    [Fact]
    public async Task Authenticated_connection_probe_returns_without_dispatching_a_command()
    {
        using var native = NativeTestAssembly.Load();
        var dispatchCount = 0;
        using var server = (IDisposable)CreateServer(native, () => Interlocked.Increment(ref dispatchCount));
        BridgeTestSupport.Invoke(server, "Start");
        using var client = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        var stream = client.GetStream();
        await BridgeTestSupport.WriteFrameAsync(stream, BridgeTestSupport.AuthenticationJson());
        using var auth = await BridgeTestSupport.ReadFrameAsync(stream);
        Assert.Equal("authenticated", auth!.RootElement.GetProperty("type").GetString());
        await BridgeTestSupport.WriteFrameAsync(stream, """{"type":"connectionProbe","nonce":"0123456789abcdef0123456789abcdef"}""");
        using var reply = await BridgeTestSupport.ReadFrameAsync(stream);
        Assert.Equal("connectionProbeAck", reply!.RootElement.GetProperty("type").GetString());
        Assert.Equal("0123456789abcdef0123456789abcdef", reply.RootElement.GetProperty("nonce").GetString());
        Assert.Equal(0, Volatile.Read(ref dispatchCount));
    }

    [Fact]
    public async Task Authenticated_commands_are_dispatched_once_and_return_one_strict_response()
    {
        using var native = NativeTestAssembly.Load();
        var dispatchCount = 0;
        string? dispatchedName = null;
        using var server = (IDisposable)CreateServer(
            native,
            () => Interlocked.Increment(ref dispatchCount),
            (name, _, includeDelta, includeHealth, _) =>
            {
                dispatchedName = name;
                Assert.True(includeDelta);
                Assert.False(includeHealth);
                return Task.FromResult(Encoding.UTF8.GetBytes("""{"answer":42}"""));
            }
        );
        BridgeTestSupport.Invoke(server, "Start");
        using var client = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        var stream = client.GetStream();
        await BridgeTestSupport.WriteFrameAsync(stream, BridgeTestSupport.AuthenticationJson());
        using var authResponse = await BridgeTestSupport.ReadFrameAsync(stream);
        Assert.NotNull(authResponse);
        Assert.Equal("authenticated", authResponse!.RootElement.GetProperty("type").GetString());
        await BridgeTestSupport.WriteFrameAsync(stream, """{"type":"describe_capabilities","params":{}}""");
        using var rejected = await BridgeTestSupport.ReadFrameAsync(stream);
        Assert.Equal("error", rejected!.RootElement.GetProperty("status").GetString());
        Assert.Equal(0, Volatile.Read(ref dispatchCount));

        await BridgeTestSupport.WriteFrameAsync(
            stream,
            $$$"""{"type":"describe_capabilities","params":{},"include_delta":true,"target":{"instance_id":"{{{InstanceIdentity}}}"}}"""
        );
        using var commandResponse = await BridgeTestSupport.ReadFrameAsync(stream);

        Assert.NotNull(commandResponse);
        Assert.Equal("success", commandResponse!.RootElement.GetProperty("status").GetString());
        Assert.Equal(42, commandResponse.RootElement.GetProperty("result").GetProperty("answer").GetInt32());
        Assert.Equal("describe_capabilities", dispatchedName);
        Assert.Equal(1, Volatile.Read(ref dispatchCount));
    }

    [Fact]
    public async Task Accepts_independently_authenticated_provider_sockets()
    {
        using var native = NativeTestAssembly.Load();
        using var server = (IDisposable)CreateServer(native);
        BridgeTestSupport.Invoke(server, "Start");
        using var first = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        await BridgeTestSupport.WriteFrameAsync(first.GetStream(), BridgeTestSupport.AuthenticationJson());
        using var firstResponse = await BridgeTestSupport.ReadFrameAsync(first.GetStream());
        Assert.NotNull(firstResponse);
        Assert.Equal("authenticated", firstResponse!.RootElement.GetProperty("type").GetString());

        using var second = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        await BridgeTestSupport.WriteFrameAsync(second.GetStream(), BridgeTestSupport.AuthenticationJson());
        using var secondResponse = await ReadWithTimeoutAsync(second.GetStream());

        Assert.NotNull(secondResponse);
        Assert.Equal("authenticated", secondResponse!.RootElement.GetProperty("type").GetString());
        Assert.True(first.Connected);
    }

    [Fact]
    public async Task Recoverable_request_id_cannot_replace_the_document_target()
    {
        using var native = NativeTestAssembly.Load();
        var dispatchCount = 0;
        using var server = (IDisposable)CreateServer(native, () => Interlocked.Increment(ref dispatchCount));
        BridgeTestSupport.Invoke(server, "Start");
        using var client = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        var stream = client.GetStream();
        await BridgeTestSupport.WriteFrameAsync(stream, BridgeTestSupport.AuthenticationJson());
        using var auth = await ReadWithTimeoutAsync(stream);
        Assert.Equal("authenticated", auth!.RootElement.GetProperty("type").GetString());
        await BridgeTestSupport.WriteFrameAsync(stream,
            $$$"""{"type":"execute_rhinoscript_python_code","params":{"code":"print(1)"},"request_id":"{{{Guid.NewGuid():N}}}"}""");
        using var rejected = await ReadWithTimeoutAsync(stream);
        Assert.Equal("error", rejected!.RootElement.GetProperty("status").GetString());
        Assert.Equal("invalidParameters", rejected.RootElement.GetProperty("category").GetString());
        Assert.Equal(0, Volatile.Read(ref dispatchCount));
    }

    [Fact]
    public async Task Timed_out_script_reply_is_available_on_a_new_socket_without_replay()
    {
        using var native = NativeTestAssembly.Load();
        var entered = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var finish = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var dispatchCount = 0;
        using var server = (IDisposable)CreateServer(native, () => Interlocked.Increment(ref dispatchCount),
            async (name, _, _, _, _) =>
            {
                if (name == "execute_rhinoscript_python_code")
                {
                    entered.TrySetResult();
                    await finish.Task;
                }
                return Encoding.UTF8.GetBytes("""{"answer":42}""");
            });
        BridgeTestSupport.Invoke(server, "Start");
        var id = Guid.NewGuid().ToString("N");
        var first = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        await BridgeTestSupport.WriteFrameAsync(first.GetStream(), BridgeTestSupport.AuthenticationJson());
        using var firstAuth = await ReadWithTimeoutAsync(first.GetStream());
        Assert.Equal("authenticated", firstAuth!.RootElement.GetProperty("type").GetString());
        await BridgeTestSupport.WriteFrameAsync(first.GetStream(),
            $$$"""{"type":"execute_rhinoscript_python_code","params":{},"request_id":"{{{id}}}","target":{"instance_id":"{{{InstanceIdentity}}}","rhino_document_id":1}}""");
        try
        {
            await entered.Task.WaitAsync(TimeSpan.FromSeconds(3), TestContext.Current.CancellationToken);
        }
        finally
        {
            first.Dispose();
            finish.TrySetResult();
        }

        using var second = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
        var stream = second.GetStream();
        await BridgeTestSupport.WriteFrameAsync(stream, BridgeTestSupport.AuthenticationJson());
        using var secondAuth = await ReadWithTimeoutAsync(stream);
        Assert.Equal("authenticated", secondAuth!.RootElement.GetProperty("type").GetString());
        await BridgeTestSupport.WriteFrameAsync(stream, $$$"""{"type":"lastCommandResult","request_id":"{{{id}}}"}""");
        using var reply = await ReadWithTimeoutAsync(stream);
        Assert.Equal(42, reply!.RootElement.GetProperty("result").GetProperty("answer").GetInt32());
        Assert.Equal(1, Volatile.Read(ref dispatchCount));

        var next = Guid.NewGuid().ToString("N");
        await BridgeTestSupport.WriteFrameAsync(stream,
            $$$"""{"type":"get_document_summary","params":{},"request_id":"{{{next}}}","target":{"instance_id":"{{{InstanceIdentity}}}","rhino_document_id":1}}""");
        using var following = await ReadWithTimeoutAsync(stream);
        Assert.Equal("success", following!.RootElement.GetProperty("status").GetString());
        Assert.Equal(2, Volatile.Read(ref dispatchCount));
    }

    [Fact]
    public async Task Logical_session_ownership_survives_an_authenticated_reconnect()
    {
        using var native = NativeTestAssembly.Load();
        var serverType = BridgeTestSupport.RequireType(native, "RhinoMcpBridge.BridgeServer");
        var lease = BridgeTestSupport.CreateLease(native);
        var owners = new System.Collections.Concurrent.ConcurrentQueue<string>();
        Func<string, string, bool, bool, string, CancellationToken, Task<byte[]>> executor =
            (_, _, _, _, owner, _) =>
            {
                owners.Enqueue(owner);
                return Task.FromResult(Encoding.UTF8.GetBytes("{}"));
            };
        Action<string> disconnected = _ => { };
        using var server = (IDisposable)Activator.CreateInstance(serverType, [lease, executor, disconnected])!;
        BridgeTestSupport.Invoke(server, "Start");

        async Task InvokeFrom(string logicalSession)
        {
            using var connection = await BridgeTestSupport.ConnectLoopbackAsync(Port(server));
            using var stream = connection.GetStream();
            await BridgeTestSupport.WriteFrameAsync(stream, BridgeTestSupport.AuthenticationJson());
            using var auth = await ReadWithTimeoutAsync(stream);
            Assert.Equal("authenticated", auth!.RootElement.GetProperty("type").GetString());
            await BridgeTestSupport.WriteFrameAsync(stream,
                $$$"""{"type":"describe_capabilities","params":{},"session":"{{{logicalSession}}}","target":{"instance_id":"{{{InstanceIdentity}}}"}}""");
            using var response = await ReadWithTimeoutAsync(stream);
            Assert.Equal("success", response!.RootElement.GetProperty("status").GetString());
        }

        var first = Guid.NewGuid().ToString("N");
        var other = Guid.NewGuid().ToString("N");
        await InvokeFrom(first);
        await InvokeFrom(other);
        await InvokeFrom(first);
        Assert.Equal(new[] { $"session:{first}", $"session:{other}", $"session:{first}" }, owners.ToArray());
    }

    private static object CreateServer(
        NativeTestAssembly native,
        Action? onDispatch = null,
        Func<string, string, bool, bool, CancellationToken, Task<byte[]>>? executor = null
    )
    {
        var lease = BridgeTestSupport.CreateLease(native);
        executor ??= (_, _, _, _, _) => Task.FromResult(Encoding.UTF8.GetBytes("{}"));
        var trackingExecutor = new Func<string, string, bool, bool, CancellationToken, Task<byte[]>>(
            async (name, parameters, includeDelta, includeHealth, cancellationToken) =>
            {
                onDispatch?.Invoke();
                return await executor(name, parameters, includeDelta, includeHealth, cancellationToken);
            }
        );
        return BridgeTestSupport.CreateBridgeServer(native, lease, trackingExecutor);
    }

    private static int Port(object server) => Convert.ToInt32(BridgeTestSupport.Property(server, "Port"));

    private static async Task<JsonDocument?> ReadWithTimeoutAsync(Stream stream)
    {
        using var timeout = new CancellationTokenSource(TimeSpan.FromSeconds(2));
        return await BridgeTestSupport.ReadFrameAsync(new CancellableStream(stream, timeout.Token));
    }

    private sealed class CancellableStream(Stream inner, CancellationToken cancellationToken) : Stream
    {
        public override bool CanRead => inner.CanRead;
        public override bool CanSeek => false;
        public override bool CanWrite => inner.CanWrite;
        public override long Length => throw new NotSupportedException();
        public override long Position { get => throw new NotSupportedException(); set => throw new NotSupportedException(); }
        public override void Flush() => inner.Flush();
        public override int Read(byte[] buffer, int offset, int count) => inner.Read(buffer, offset, count);
        public override Task<int> ReadAsync(byte[] buffer, int offset, int count, CancellationToken token) =>
            inner.ReadAsync(buffer, offset, count, cancellationToken);
        public override long Seek(long offset, SeekOrigin origin) => throw new NotSupportedException();
        public override void SetLength(long value) => throw new NotSupportedException();
        public override void Write(byte[] buffer, int offset, int count) => inner.Write(buffer, offset, count);
    }
}
