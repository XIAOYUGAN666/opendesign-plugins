using System.Text.Json;
using Grasshopper;
using Grasshopper.Kernel;
using Rhino;
using Rhino.FileIO;

namespace RhinoMcpBridge.Functions;

internal static class ModelDocumentFiles
{
    [McpCommand("save_rhino_document", ReadOnly = false, SupportsDryRun = false)]
    internal static object SaveRhino(RequestContext context, JsonElement parameters)
    {
        var document = RequireRhino(context, parameters);
        var path = SavePath(parameters, document.Path, ".3dm");
        var saveInPlace = SamePath(document.Path, path);
        if (saveInPlace && document.IsReadOnly)
            throw new NativeCommandException("documentReadOnly", "Rhino opened this document read-only. Save As to a different file.");
        using var options = new FileWriteOptions
        {
            SuppressDialogBoxes = true,
            SuppressAllInput = true,
            UpdateDocumentPath = true,
        };
        var small = NativeFunctions.Boolean(parameters, "save_small");
        if (small)
            options.IncludeRenderMeshes = false;
        var saved = saveInPlace && !small ? document.Save() : document.WriteFile(path, options);
        if (!saved || !File.Exists(path) || !SamePath(document.Path, path))
            throw new NativeCommandException("documentSaveUnconfirmed", "Rhino did not confirm saving the requested document.");
        return RhinoDocument(document);
    }

    [McpCommand("open_rhino_document", ReadOnly = false, SupportsDryRun = false)]
    internal static object OpenRhino(RequestContext context, JsonElement parameters)
    {
        var current = RequireRhino(context, parameters);
        var path = ExistingPath(parameters, ".3dm");
        if (SamePath(current.Path, path))
            return RhinoDocument(current, false);
        if (current.Modified)
            throw new NativeCommandException("unsavedDocumentChanges", "Save the current Rhino document before opening a different file.");
        var document = RhinoDoc.Open(path, out var alreadyOpen);
        if (document is null || !SamePath(document.Path, path))
        {
            throw new NativeCommandException("documentOpenUnconfirmed", "Rhino did not confirm the requested file as the active document.");
        }
        return RhinoDocument(document, !alreadyOpen);
    }

    [McpCommand("gh_save_document", ReadOnly = false, SupportsDryRun = false)]
    internal static object SaveGrasshopper(RequestContext context, JsonElement parameters)
    {
        var definition = context.RequireGrasshopperDocument();
        if (definition.DocumentID != NativeFunctions.Id(parameters, "gh_document_id"))
            throw new NativeCommandException("documentMismatch", "The active Grasshopper definition changed. Read its current identity again.");
        var path = SavePath(parameters, definition.FilePath, ".gh");
        if (!new GH_DocumentIO(definition).SaveQuiet(path) || !File.Exists(path))
            throw new NativeCommandException("documentSaveUnconfirmed", "Grasshopper did not confirm saving the requested definition.");

        definition.FilePath = path;
        definition.IsModified = false;
        return GrasshopperDocument(definition);
    }

    [McpCommand("gh_open_document", ReadOnly = false, SupportsDryRun = false)]
    internal static object OpenGrasshopper(RequestContext context, JsonElement parameters)
    {
        RequireRhino(context, parameters);
        var path = ExistingPath(parameters, ".gh");
        var (_, canvas, _) = GrasshopperDocumentCommands.EnsureDocument(
            context, openCanvas: true, makeActive: false, newIfMissing: false);
        var server = Instances.DocumentServer;
        if (canvas is null || server is null)
            throw new NativeCommandException("documentOpenUnconfirmed", "The Grasshopper editor is not available.");

        var existingIndex = server.IndexOf(path);
        var existing = existingIndex < 0 ? null : server[existingIndex];
        if (existing?.IsModified == true)
            throw new NativeCommandException("unsavedDocumentChanges", "Save the currently loaded definition before reopening its file.");
        var archive = new GH_DocumentIO();
        if (!archive.Open(path) || archive.Document is not { } definition)
            throw new NativeCommandException("documentOpenUnconfirmed", "Grasshopper could not read the requested definition.");

        if (existing is not null)
            server.RemoveDocument(existing);
        server.AddDocument(definition);
        if (!server.Contains(definition))
        {
            if (existing is not null)
                server.AddDocument(existing);
            throw new NativeCommandException("documentOpenUnconfirmed", "Grasshopper could not register the reopened definition.");
        }
        server.PromoteDocument(definition);
        canvas.Document = definition;
        Instances.InvalidateCanvas();
        Instances.RedrawCanvas();
        return GrasshopperDocument(definition, true);
    }

    private static string PairKey(JsonElement parameters)
    {
        var key = NativeFunctions.Text(parameters, "key");
        if (key != "OD.RFEMHandoff" && key != "OD.HandoffRevision")
            throw new NativeCommandException("invalidParameters", "Invalid pairing key.");
        return key;
    }

    private static string Revision(string value)
    {
        using var hash = System.Security.Cryptography.SHA256.Create();
        return BitConverter.ToString(hash.ComputeHash(System.Text.Encoding.UTF8.GetBytes(value))).Replace("-", "");
    }

    [McpCommand("get_document_pairing", ReadOnly = true, SupportsDryRun = false)]
    internal static object ReadPair(RequestContext context, JsonElement parameters)
    {
        var doc = RequireRhino(context, parameters);
        var value = doc.Strings.GetValue(PairKey(parameters)) ?? "";
        int start = NativeFunctions.Property(parameters, "offset").GetInt32();
        if (start < 0 || start > value.Length || (start < value.Length && char.IsLowSurrogate(value[start])))
            throw new NativeCommandException("invalidParameters", "Invalid offset.");
        var end = start + Math.Min(value.Length - start, 8000);
        if (end < value.Length && char.IsLowSurrogate(value[end])) end--;
        return new { revision = Revision(value), page = value.Substring(start, end - start), next = end, length = value.Length };
    }

    [McpCommand("set_document_pairing", ReadOnly = false, SupportsDryRun = false)]
    internal static object WritePair(RequestContext context, JsonElement parameters)
    {
        var doc = RequireRhino(context, parameters);
        var key = PairKey(parameters);
        var value = NativeFunctions.Text(parameters, "value");
        if (doc.IsReadOnly || string.IsNullOrEmpty(value) || value!.Length > 12000 ||
            Revision(doc.Strings.GetValue(key) ?? "") != NativeFunctions.Text(parameters, "expected_revision"))
            throw new NativeCommandException("pairMismatch", "Read the current handoff before writing.");
        doc.Strings.SetString(key, value);
        if (doc.Strings.GetValue(key) != value)
            throw new NativeCommandException("pairUnconfirmed", "Read back the handoff.");
        return new { revision = Revision(value), length = value.Length };
    }

    private static RhinoDoc RequireRhino(RequestContext context, JsonElement parameters)
    {
        var document = context.RhinoDocument;
        if (document.RuntimeSerialNumber != NativeFunctions.Property(parameters, "rhino_document_id").GetUInt32())
            throw new NativeCommandException("documentMismatch", "The active Rhino document changed. Read its current identity again.");
        return document;
    }

    private static string SavePath(JsonElement parameters, string? current, string extension)
    {
        var path = RequirePath(NativeFunctions.Text(parameters, "file_path"), extension);
        var valid = NativeFunctions.Text(parameters, "action") switch
        {
            "update" => SamePath(current, path) && File.Exists(path),
            "create" => string.IsNullOrWhiteSpace(current) && !File.Exists(path),
            "save_as" => !string.IsNullOrWhiteSpace(current) && !SamePath(current, path) && !File.Exists(path),
            _ => false
        };
        if (!valid)
            throw new NativeCommandException("documentTargetMismatch", "Recheck the current document and save action.");
        if (File.Exists(path) && !SamePath(current, path))
            throw new NativeCommandException("documentFileExists", "A different document already exists at the requested location.");
        return path;
    }

    internal static string ExistingPath(JsonElement parameters, string extension)
    {
        var path = RequirePath(NativeFunctions.Text(parameters, "file_path"), extension);
        if (!File.Exists(path))
            throw new NativeCommandException("documentFileNotFound", "The requested document file could not be found.");
        return path;
    }

    private static string RequirePath(string? value, string extension)
    {
        if (string.IsNullOrWhiteSpace(value)
            || !Uri.TryCreate(value, UriKind.Absolute, out var uri) || !uri.IsFile
            || !Path.IsPathRooted(value)
            || !string.Equals(Path.GetExtension(value), extension, StringComparison.OrdinalIgnoreCase))
        {
            throw new NativeCommandException("invalidParameters", $"An absolute {extension} file path is required.");
        }
        return Path.GetFullPath(value);
    }

    private static bool SamePath(string? current, string target) =>
        !string.IsNullOrEmpty(current) && string.Equals(Path.GetFullPath(current), target, StringComparison.OrdinalIgnoreCase);

    private static object RhinoDocument(RhinoDoc document, bool? openedFromDisk = null) => new
    {
        rhino_document_id = document.RuntimeSerialNumber,
        file_name = Path.GetFileName(document.Path),
        is_modified = document.Modified,
        opened_from_disk = openedFromDisk,
    };

    private static object GrasshopperDocument(GH_Document definition, bool? openedFromDisk = null) => new
    {
        gh_document_id = definition.DocumentID,
        file_name = Path.GetFileName(definition.FilePath),
        is_modified = definition.IsModified,
        opened_from_disk = openedFromDisk,
    };
}
