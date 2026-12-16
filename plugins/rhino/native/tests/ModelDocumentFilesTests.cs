using System.Reflection;
using System.Text.Json;
using Xunit;

namespace RhinoMcpBridge.Tests;

public sealed class ModelDocumentFilesTests
{
    [Fact]
    public void SaveModeRejectsDifferentCurrentFile()
    {
        using var native = NativeTestAssembly.Load();
        var type = native.Assembly.GetType("RhinoMcpBridge.Functions.ModelDocumentFiles", true)!;
        var save = type.GetMethod("SavePath", BindingFlags.Static | BindingFlags.NonPublic)!;
        var directory = Directory.CreateTempSubdirectory();
        try
        {
            var current = Path.Combine(directory.FullName, "current.gh");
            var other = Path.Combine(directory.FullName, "next.gh");
            File.WriteAllText(current, "unchanged");
            object? Try(string action, string path, string? bound) => save.Invoke(
                null, new object?[] { JsonSerializer.SerializeToElement(new { action, file_path = path }), bound, ".gh" });
            Assert.Equal(current, Try("update", current, current));
            Assert.Equal(other, Try("create", other, null));
            Assert.Equal(other, Try("save_as", other, current));
            Assert.Throws<TargetInvocationException>(() => Try("update", other, current));
            Assert.Throws<TargetInvocationException>(() => Try("save_as", current, other));
            Assert.Throws<TargetInvocationException>(() => Try("create", other, current));
            Assert.Equal("unchanged", File.ReadAllText(current));
        }
        finally { directory.Delete(true); }
    }
}
