using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;
using Rhino;
using Rhino.PlugIns;
using Eto.Forms;

namespace RhinoMcpBridge;

// Instance metadata belongs to the native plug-in. File paths and window handles
// stay inside the plug-in and its Connector, outside the application projection.
internal sealed class InstanceStatusFile : IDisposable
{
    private static readonly int Pid = Process.GetCurrentProcess().Id;
    private static readonly long Creation = Process.GetCurrentProcess().StartTime.ToUniversalTime().ToFileTimeUtc();
    internal const int ManagementProtocol = 2;
    internal static string ProcessCreation => Creation.ToString(System.Globalization.CultureInfo.InvariantCulture);
    internal static readonly string Identity = CreateIdentity();
    private static readonly Guid GrasshopperId = new("b45a29b1-4343-4035-989e-044e8580d9cf");
    private static readonly string DirectoryPath = Path.Combine(
        System.Environment.GetFolderPath(System.Environment.SpecialFolder.LocalApplicationData), "RhinoMcpBridge", "instances");
    private readonly string _path = Path.Combine(DirectoryPath, $"{Pid}.json");
    private readonly BridgeController _controller;
    private readonly UITimer _timer = new() { Interval = 1 };

    internal static string ControlPipe => $"{ControlPipeClient.PipeName}-{Pid}";
    internal static string ManagementPipe => $"rhino-mcp-management-v{ManagementProtocol}-{Pid}-{ProcessCreation}";
    internal InstanceStatusFile(BridgeController controller) => _controller = controller;

    private static string CreateIdentity()
    {
        using var sha256 = SHA256.Create();
        var pid = Pid.ToString(System.Globalization.CultureInfo.InvariantCulture);
        var hash = sha256.ComputeHash(Encoding.ASCII.GetBytes($"rhino.exe:{pid}:{ProcessCreation}"));
        return "si_" + string.Concat(hash.Select(value => value.ToString("x2")));
    }

    internal void Start()
    {
        _timer.Elapsed += Update;
        _timer.Start();
        Write();
    }

    public void Dispose()
    {
        _timer.Stop();
        _timer.Elapsed -= Update;
        _timer.Dispose();
        try { File.Delete(_path); }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
    }

    private void Update(object? sender, EventArgs args) => Write();

    internal void Write()
    {
        try
        {
            var doc = RhinoActiveDocumentSource.CaptureRhinoDocument();
            var listener = _controller.ListenerStatus();
            PlugIn.PlugInExists(GrasshopperId, out var loaded, out _);
            var ghName = loaded ? RhinoActiveDocumentSource.LoadedGrasshopperName() : null;
            var clients = _controller.ClientStatus();
            var payload = new
            {
                managementProtocol = ManagementProtocol,
                pid = Pid,
                created = ProcessCreation,
                updatedAt = DateTimeOffset.UtcNow,
                softwareVersion = RhinoApp.Version.ToString(),
                bridgeVersion = typeof(InstanceStatusFile).Assembly.GetName().Version?.ToString(3),
                documentName = doc?.Name,
                grasshopperLoaded = loaded,
                grasshopperDocumentName = ghName,
                port = listener?.Port,
                portSource = listener?.Source,
                startedAt = listener?.StartedAt,
                status = listener is null ? "stopped" : clients.Length == 0 ? "listening" : "connected",
                clients,
                activity = _controller.ListenerActivity(),
                windowHandle = RhinoApp.MainWindowHandle().ToInt64(),
            };
            Directory.CreateDirectory(DirectoryPath);
            var temporary = _path + ".tmp";
            File.WriteAllBytes(temporary, BridgeWire.Serialize(payload));
            if (File.Exists(_path))
                File.Replace(temporary, _path, null);
            else
                File.Move(temporary, _path);
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
    }

}
