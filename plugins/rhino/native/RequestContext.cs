using Grasshopper;
using Grasshopper.GUI.Canvas;
using Grasshopper.Kernel;
using Rhino;

namespace RhinoMcpBridge;

internal interface IActiveDocumentSource
{
    ActiveDocumentSnapshot Capture();

    GH_Canvas? ActiveGrasshopperCanvas { get; }
}

internal sealed record ActiveDocumentSnapshot(
    RhinoDoc? RhinoDocument,
    GH_Document? GrasshopperDocument,
    GH_Canvas? GrasshopperCanvas,
    double AbsoluteTolerance,
    double AngleToleranceRadians,
    UnitSystem ModelUnitSystem
);

internal sealed record BridgeCommandTarget(string InstanceId, uint? RhinoDocumentId, Guid? GrasshopperDocumentId)
{
    internal void Validate(
        uint actualRhino, Guid? actualGrasshopper, string commandType, bool readOnly,
        string actualInstance, bool documentReadOnly
    )
    {
        if (InstanceId != actualInstance)
            throw new NativeCommandException("rhinoInstanceChanged", "Selected Rhino instance changed. Discover the instance again.");
        if (RhinoDocumentId is { } expected && expected != actualRhino)
            throw new NativeCommandException("rhinoDocumentChanged", "The Rhino document changed. Read get_context again before proceeding.");
        if (RhinoDocumentId is null && commandType is not ("get_context" or "describe_capabilities"))
            throw new NativeCommandException("rhinoDocumentRequired", "Read get_context and pass its Rhino document identity.");
        // File operations separately validate the source and destination so a protected
        // document can still be copied. GH graph edits target the definition itself.
        if (documentReadOnly && !readOnly && commandType is not ("open_rhino_document" or "save_rhino_document")
            && (!commandType.StartsWith("gh_", StringComparison.Ordinal) || commandType == "gh_apply_outputs"))
            throw new NativeCommandException("documentReadOnly", "The active Rhino document is read-only. Switch to an authorized working copy and verify get_context.");
        if (GrasshopperDocumentId is { } definition && definition != actualGrasshopper)
            throw new NativeCommandException("grasshopperDocumentChanged", "The Grasshopper definition changed. Read the active definition again.");
        if (GrasshopperDocumentId is null && actualGrasshopper is not null && !readOnly &&
            commandType.StartsWith("gh_", StringComparison.Ordinal))
            throw new NativeCommandException("grasshopperDocumentRequired", "Read gh_get_document_info and pass the active Grasshopper identity.");
    }
}

internal sealed class RhinoActiveDocumentSource : IActiveDocumentSource
{
    private static GH_Canvas? CurrentGrasshopperCanvas => Instances.ActiveCanvas;
    private static GH_Document? CurrentGrasshopperDocument => Instances.ActiveDocument;

    public GH_Canvas? ActiveGrasshopperCanvas => CurrentGrasshopperCanvas;
    internal static RhinoDoc? CaptureRhinoDocument() => RhinoDoc.ActiveDoc;

    [System.Runtime.CompilerServices.MethodImpl(System.Runtime.CompilerServices.MethodImplOptions.NoInlining)]
    internal static string? LoadedGrasshopperName() =>
        (CurrentGrasshopperCanvas?.Document ?? CurrentGrasshopperDocument)?.DisplayName;

    public ActiveDocumentSnapshot Capture()
    {
        var document = CaptureRhinoDocument();
        var canvas = CurrentGrasshopperCanvas;
        var grasshopperDocument = canvas?.Document ?? CurrentGrasshopperDocument;

        return new ActiveDocumentSnapshot(
            document,
            grasshopperDocument,
            canvas,
            document?.ModelAbsoluteTolerance ?? 0,
            document?.ModelAngleToleranceRadians ?? 0,
            document?.ModelUnitSystem ?? default
        );
    }
}

internal sealed record RequestContext(
    RhinoDoc RhinoDocument,
    GH_Document? GrasshopperDocument,
    GH_Canvas? GrasshopperCanvas,
    double AbsoluteTolerance,
    double AngleToleranceRadians,
    UnitSystem ModelUnitSystem,
    string RequestId,
    CancellationToken CancellationToken
)
{
    internal IActiveDocumentSource? ActiveDocumentSource { get; init; }
    internal GH_Document? ScriptDefinition { get; init; }
    internal Functions.UndoGroups? UndoGroupService { get; init; }
    internal string CommandOwner { get; init; } = "";
    internal bool InUndoGroup { get; init; }

    public GH_Document RequireGrasshopperDocument() =>
        GrasshopperDocument
        ?? throw new NativeCommandException(
            "noActiveGrasshopperDocument",
            "No active Grasshopper document is available."
        );
}

internal static class RequestContextFactory
{
    public static RequestContext Capture(
        IActiveDocumentSource source,
        string requestId,
        CancellationToken cancellationToken
    )
    {
        if (source is null)
        {
            throw new ArgumentNullException(nameof(source));
        }

        return CreateContext(source.Capture(), source, requestId, cancellationToken);
    }

    internal static RequestContext CreateContext(
        ActiveDocumentSnapshot snapshot,
        IActiveDocumentSource? source,
        string requestId,
        CancellationToken cancellationToken
    )
    {
        if (snapshot is null)
        {
            throw new ArgumentNullException(nameof(snapshot));
        }

        if (string.IsNullOrWhiteSpace(requestId) || requestId.Length > 128)
        {
            throw new ArgumentException("Request identity is invalid.", nameof(requestId));
        }

        var document = snapshot.RhinoDocument;
        if (document is null)
        {
            throw new NativeCommandException("noActiveDocument", "No active Rhino document is available.");
        }

        return new RequestContext(
            document,
            snapshot.GrasshopperDocument,
            snapshot.GrasshopperCanvas,
            snapshot.AbsoluteTolerance,
            snapshot.AngleToleranceRadians,
            snapshot.ModelUnitSystem,
            requestId,
            cancellationToken
        )
        {
            ActiveDocumentSource = source,
        };
    }

    internal static bool TryOpenGrasshopperDocument(
        RequestContext context,
        GH_Document document,
        bool openCanvas,
        bool makeActive
    )
    {
        if (!openCanvas && !makeActive)
        {
            return false;
        }

        if (openCanvas)
        {
            RhinoApp.RunScript(context.RhinoDocument.RuntimeSerialNumber, "_Grasshopper", false);
        }

        var canvas = context.GrasshopperCanvas ?? context.ActiveDocumentSource?.ActiveGrasshopperCanvas;
        if (canvas is null)
        {
            return false;
        }

        canvas.Document = document;
        return ReferenceEquals(canvas.Document, document);
    }
}

internal sealed class NativeCommandException(string category, string safeMessage)
    : InvalidOperationException(safeMessage)
{
    public string Category { get; } = category;

    public string SafeMessage { get; } = safeMessage;
}
