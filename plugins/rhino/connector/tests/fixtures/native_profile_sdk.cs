// Extension of the opt-in SDK probe. All data is synthetic and written to pytest's temp folder.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Threading;
using System.Web.Script.Serialization;
using Rhino;
using Rhino.DocObjects;
using Rhino.Geometry;

internal static partial class NativeDeleteSdkProbe
{
    static string Json(object value) { return new JavaScriptSerializer().Serialize(value); }

    static object RunProbeScript(RhinoDoc doc, string script)
    {
        return bridge.GetType("RhinoMcpBridge.Functions.ExecuteRhinoCommonCSharp", true)
            .GetMethod("RunScript", BindingFlags.Static | BindingFlags.NonPublic)
            .Invoke(null, new object[] {doc, script, CancellationToken.None, null});
    }

    static void ProbeProfiles(List<object> cases)
    {
        using (var doc = RhinoDoc.CreateHeadless(null))
        {
            doc.ModelAbsoluteTolerance = .001;
            var group = doc.Layers.Add(new Layer {Name = "Parent", IsVisible = false});
            var hidden = doc.Layers.Add(new Layer {Name = "Child", ParentLayerId = doc.Layers[group].Id});
            var attributes = doc.CreateDefaultAttributes();
            attributes.LayerIndex = hidden;
            attributes.Name = "Hidden box";
            attributes.SetUserString("Identity", "example");
            var box = Brep.CreateFromBox(new BoundingBox(0,0,0,7,11,93));
            box.Rotate(.62, new Vector3d(1,2,3), new Point3d(4,5,6));
            var boxId = doc.Objects.AddBrep(box, attributes);
            var pipe = new Cylinder(new Circle(Plane.WorldXY, 23),97).ToBrep(true,true);
            var cylinderId = doc.Objects.AddBrep(pipe);
            var pointId = doc.Objects.AddPoint(new Point3d(30,40,50));
            doc.Objects.Lock(pointId, true);
            var path = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "profile-view.3dm");
            var context = contextConstructor.Invoke(new object[] { doc, null, null, .001, .017,
                doc.ModelUnitSystem, "sdk-roundtrip", CancellationToken.None });
            foreach (string action in new string[] {"create","update"})
            {
                var args = Json(new {rhino_document_id = doc.RuntimeSerialNumber, action, file_path=path, save_small=true});
                var saved = InvokeCommand(context, "ModelDocumentFiles", "SaveRhino", args);
                var read = InvokeCommand(context, "ArchiveSummary", "Inspect", Json(new {file_path=path}));
                cases.Add(new {kind="archive_"+action, saved, read, expected = new [] {boxId,cylinderId,pointId}});
                doc.Strings.SetString("changed", action);
            }
            var inspect = RunProbeScript(doc, @"
var objects = profiles.Objects();
var box = objects.Single(x => x.Attributes.Name == ""Hidden box"");
var m = profiles.Measure((Brep)box.Geometry);
output.Append(objects.Length + "" "" + m.IsSolid + "" "" + Math.Round(m.Length) + "" "" +
    Math.Round(m.Width) + "" "" + Math.Round(m.Thickness) + "" "" + (m.ZRatio>.8 && m.ZRatio<1));
");
            cases.Add(new {kind="profiles", inspect});
            var trial = RunProbeScript(doc, @"
Curve Polygon(int n,double r, double x=0, bool dent=false) {
    var vs = Enumerable.Range(0,n).Select(i => {
        double a=2*Math.PI*i/n, s=(dent && i==4)?.89*r:r;
        return new Point3d(x+s*Math.Cos(a),s*Math.Sin(a),0);
    }).ToList();
    vs.Add(vs[0]);
    return new PolylineCurve(vs);
}
Brep Prism(Curve c,params Curve[] holes) {
    // Explicit trimmed caps and independent side faces simulate imported facets.
    var loops=new []{c}.Concat(holes).ToList();
    var bottom=Brep.CreatePlanarBreps(loops,.001).Single();
    var top=bottom.DuplicateBrep();
    Vector3d step=new Vector3d(0,0,16);
    top.Translate(step);
    var faces=new List<Brep>{bottom,top};
    foreach (var loop in loops)
        foreach(var side in loop.DuplicateSegments())
            faces.Add(Surface.CreateExtrusion(side,step).ToBrep());
    var solid=Brep.JoinBreps(faces,.001).Single();
    if (solid.SolidOrientation==BrepSolidOrientation.Inward)solid.Flip();
    if (!solid.IsSolid || !solid.IsValid)throw new Exception(""Fixture did not close"");
    solid.Rotate(.66,new Vector3d(7,-2,1),new Point3d(3,4,5));
    solid.Translate(12000,-21000,380);
    return solid;
}
void CheckShape(Brep b, int cylinders, double expected) {
    var original=b.Faces.Count;
    var candidate=profiles.Round(b);
    if (candidate.Shape==null) throw new Exception(candidate.Reason);
    var rebuilt=candidate.Shape;
    if (!rebuilt.IsSolid || !rebuilt.IsValid || rebuilt.SolidOrientation!=BrepSolidOrientation.Outward ||
        b.Faces.Count!=original || rebuilt.Faces.Count(f=>f.IsCylinder(.001))!=cylinders ||
        Math.Abs(rebuilt.GetVolume()-expected)>expected*.00001 ||
        candidate.OuterRounds+candidate.Bores!=cylinders)throw new Exception(""Shape or volume mismatch"");
    if(profiles.Round(rebuilt).Shape!=null) throw new Exception(""Proposal reapplied"");
    output.Append(candidate.OuterRounds + ""/"" + candidate.Bores + "" "");
}
CheckShape(Prism(Polygon(20,20)),1,Math.PI*400*16);
CheckShape(Prism(Polygon(28,13),Polygon(28,8)),2,Math.PI*(169-64)*16);
var plate=new Rectangle3d(Plane.WorldXY,new Interval(-50,50),new Interval(-30,30)).ToPolyline().ToPolylineCurve();
CheckShape(Prism(plate,Polygon(32,8,15),Polygon(24,6,-20),Polygon(6,4)),2,
    (6000-Math.PI*100-24*Math.Sqrt(3))*16);
var neg=new[]{Prism(Polygon(6,15)),Prism(Polygon(16,15,0,true)),Prism(plate)};
foreach (var n in neg) if(profiles.Round(n).Shape!=null)throw new Exception(""Designed feature lost"");
output.Append(""ok"");
");
            cases.Add(new {kind="round", trial});
        }
    }
}
