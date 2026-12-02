using System.Net;
using System.Net.Sockets;
using System.Reflection;
using Xunit;

namespace RhinoMcpBridge.Tests;

public sealed class BridgePortSelectionTests
{
    [Fact]
    public void Explicit_port_conflict_does_not_fall_back()
    {
        using var native = NativeTestAssembly.Load();
        var open = BridgeTestSupport.RequireType(native, "RhinoMcpBridge.BridgePortSelection")
            .GetMethod("Open", BindingFlags.Static | BindingFlags.NonPublic)!;
        var occupied = new TcpListener(IPAddress.Loopback, 0) { ExclusiveAddressUse = true };
        occupied.Start();
        try
        {
            var port = ((IPEndPoint)occupied.LocalEndpoint).Port;
            var conflict = Assert.Throws<TargetInvocationException>(() => open.Invoke(null, [port]));
            Assert.IsType<SocketException>(conflict.InnerException);
        }
        finally
        {
            occupied.Stop();
        }
    }

    [Fact]
    public void Automatic_listeners_keep_distinct_ports_while_both_are_open()
    {
        using var native = NativeTestAssembly.Load();
        var open = BridgeTestSupport.RequireType(native, "RhinoMcpBridge.BridgePortSelection")
            .GetMethod("Open", BindingFlags.Static | BindingFlags.NonPublic)!;
        using var first = (IDisposable)open.Invoke(null, [0])!;
        using var second = (IDisposable)open.Invoke(null, [0])!;
        var firstPort = Assert.IsType<int>(BridgeTestSupport.Property(first, "Port"));
        var secondPort = Assert.IsType<int>(BridgeTestSupport.Property(second, "Port"));
        Assert.InRange(firstPort, 1, 65535);
        Assert.InRange(secondPort, 1, 65535);
        Assert.NotEqual(firstPort, secondPort);
        Assert.Equal("system", BridgeTestSupport.Property(first, "Source"));
    }
}
