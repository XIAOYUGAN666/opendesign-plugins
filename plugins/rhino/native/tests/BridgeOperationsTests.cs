using System.Net;
using System.Net.Sockets;
using System.Reflection;
using Xunit;

namespace RhinoMcpBridge.Tests;

public sealed class BridgeOperationsTests
{
    [Fact]
    public void Cold_bridge_reuses_its_port_and_requires_explicit_stop_to_change_it()
    {
        using var native = NativeTestAssembly.Load();
        using var controller = (IDisposable)BridgeTestSupport.CreateBridgeController(native, BridgeTestSupport.CreateRegistration(native));
        object Run(string action, int requested = 0) => Execute(native, controller, action, requested);

        var startup = File.ReadAllText(Path.Combine(native.PluginRoot, "native", "RhinoMcpBridgePlugin.cs"));
        Assert.DoesNotContain("StartEndpoint(", startup);
        var stopped = Run("odstatus");
        Assert.Equal("stopped", BridgeTestSupport.Property(stopped, "Status"));
        Assert.Null(BridgeTestSupport.Property(stopped, "Port"));

        var started = Run("odstart");
        Assert.Equal("started", BridgeTestSupport.Property(started, "Outcome"));
        var port = Assert.IsType<int>(BridgeTestSupport.Property(started, "Port"));
        Assert.InRange(port, 1, 65535);
        var reused = Run("odstart");
        Assert.Equal("alreadyListening", BridgeTestSupport.Property(reused, "Outcome"));
        Assert.Equal(port, BridgeTestSupport.Property(reused, "Port"));
        var refused = Run("odstart", port == 65535 ? port - 1 : port + 1);
        Assert.Equal("portChangeRequiresStop", BridgeTestSupport.Property(refused, "Reason"));
        Assert.Equal(port, BridgeTestSupport.Property(refused, "Port"));
        Assert.Equal("stopped", BridgeTestSupport.Property(Run("odstop"), "Outcome"));
        Assert.Equal("alreadyStopped", BridgeTestSupport.Property(Run("odstop"), "Outcome"));
    }

    [Fact]
    public void Occupied_port_leaves_bridge_stopped()
    {
        using var native = NativeTestAssembly.Load();
        using var controller = (IDisposable)BridgeTestSupport.CreateBridgeController(native, BridgeTestSupport.CreateRegistration(native));
        using var occupied = new TcpListener(IPAddress.Loopback, 0) { ExclusiveAddressUse = true };
        occupied.Start();
        var port = ((IPEndPoint)occupied.LocalEndpoint).Port;
        var result = Execute(native, controller, "odstart", port);
        Assert.Equal("portInUse", BridgeTestSupport.Property(result, "Reason"));
        Assert.Equal("stopped", BridgeTestSupport.Property(result, "Status"));
        Assert.Null(BridgeTestSupport.Property(result, "Port"));
    }

    private static object Execute(NativeTestAssembly native, object controller, string action, int port)
    {
        var requestType = BridgeTestSupport.RequireType(native, "RhinoMcpBridge.BridgeOperationRequest");
        var request = Activator.CreateInstance(requestType, action, port, false, false, 500);
        var operations = BridgeTestSupport.RequireType(native, "RhinoMcpBridge.BridgeOperations");
        return operations.GetMethod("Apply", BindingFlags.Static | BindingFlags.NonPublic)!
            .Invoke(null, [controller, request, null])!;
    }
}
