using System.Net;
using System.Net.Sockets;

namespace RhinoMcpBridge;

internal sealed record BridgePortBinding(TcpListener Listener, int Port, string Source) : IDisposable
{
    public void Dispose() => Listener.Stop();
}

internal static class BridgePortSelection
{
    internal static BridgePortBinding Open(int port)
    {
        if (port is < 0 or > 65535)
            throw new ArgumentOutOfRangeException(nameof(port));
        var listener = new TcpListener(IPAddress.Loopback, port) { ExclusiveAddressUse = true };
        try
        {
            listener.Start();
            var actualPort = ((IPEndPoint)listener.LocalEndpoint).Port;
            return new BridgePortBinding(listener, actualPort, port == 0 ? "system" : "explicit");
        }
        catch
        {
            listener.Stop();
            throw;
        }
    }
}
