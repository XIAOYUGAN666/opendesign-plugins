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

    static object RunProbeScript(RhinoDoc doc, string script, params string[] arguments)
    {
        return bridge.GetType("RhinoMcpBridge.Functions.ExecuteRhinoCommonCSharp", true)
            .GetMethod("RunScript", BindingFlags.Static | BindingFlags.NonPublic)
            .Invoke(null, new object[] {doc, script, CancellationToken.None, null, arguments});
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
            var inclined = RunProbeScript(doc, @"
foreach (var axis in new []{new Vector3d(3,5,6),new Vector3d(-1,.5,3)}) {
    var plane = new Plane(new Point3d(15,9,210), axis);
    using var shape = new Cylinder(new Circle(plane,7),121).ToBrep(true,true);
    var m=profiles.Measure(shape);
    if (Math.Abs(m.Length-121)>.001 || Math.Abs(m.Width-14)>.001 ||
        Math.Abs(m.Thickness-14)>.001 || m.Axis.IsParallelTo(axis,.001)==0 ||
        m.Center.DistanceTo(plane.Origin+plane.Normal*60.5)>.001)
        throw new Exception(""Oblique round measured as ""+m.Length+"",""+m.Width+"",""+m.Thickness);
}
output.Append(""measured in cylinder frame"");
");
            cases.Add(new {kind="inclined_round", inclined});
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
doc.Objects.AddBrep(Prism(Polygon(20,20)));
doc.Objects.AddBrep(Prism(Polygon(28,13),Polygon(28,8)));
doc.Objects.AddBrep(Prism(plate,Polygon(20,4)));
doc.Objects.AddBrep(Prism(Polygon(6,15)));
");
            cases.Add(new {kind="round", trial});
            var openings = RunProbeScript(doc, @"
var measures = profiles.Objects().Where(o=>o.Geometry is Brep)
   .Select(o => profiles.Measure((Brep)o.Geometry)).ToArray();
output.Append(string.Join("","",measures.Select(m=>m.Tunnels ?? -1).OrderBy(x=>x)));
var sheet = Brep.CreateFromSurface(new PlaneSurface(Plane.WorldXY,new Interval(0,120),new Interval(0,65)));
if(profiles.Measure(sheet).Tunnels!=null)throw new Exception(""Sheet is not a closed body"");
");
            cases.Add(new {kind="openings", openings});
            var before = doc.Objects.GetObjectList(ObjectType.AnyObject).Select(o => o.RuntimeSerialNumber).ToArray();
            var survey = RunProbeScript(doc, File.ReadAllText(System.Environment.GetEnvironmentVariable("RHINO_TEST_SURVEY_PATH")));
            var contrastFile = System.Environment.GetEnvironmentVariable("RHINO_TEST_CONTRAST_PATH");
            var contrast = RunProbeScript(doc, File.ReadAllText(contrastFile));
            cases.Add(new {kind="contrast", contrast});
            var after = doc.Objects.GetObjectList(ObjectType.AnyObject).Select(o => o.RuntimeSerialNumber).ToArray();
            cases.Add(new {kind="skill_survey", survey, unchanged = before.SequenceEqual(after)});
            // Page across different layers even when the first one has many more shape families.
            var first = RunProbeScript(doc, File.ReadAllText(contrastFile), "0", "2");
            var tail = RunProbeScript(doc, File.ReadAllText(contrastFile), "2", "90");
            var focused = RunProbeScript(doc, File.ReadAllText(contrastFile), "0", "10", "Parent::Child");
            cases.Add(new {kind="balanced",first,tail,focused});
            var traceFile = System.Environment.GetEnvironmentVariable("RHINO_TEST_TRACE_PATH");
            if (File.Exists(traceFile))
            {
                var state = doc.Objects.GetObjectList(ObjectType.AnyObject).ToDictionary(o=>o.Id,o=>o.RuntimeSerialNumber);
                var sampleTrace = RunProbeScript(doc,File.ReadAllText(traceFile),boxId.ToString(),pointId.ToString(),cylinderId.ToString(),Guid.NewGuid().ToString());
                cases.Add(new {kind="trace",sampleTrace,boxId,cylinderId,
                    unchanged=state.All(o=>doc.Objects.FindId(o.Key).RuntimeSerialNumber==o.Value)});
            }

            var recovery = System.Environment.GetEnvironmentVariable("RHINO_TEST_RECOVER_PATH");
            if (File.Exists(recovery))
            {
                var program = File.ReadAllText(recovery);
                var initial = doc.Objects.GetObjectList(ObjectType.AnyObject).ToDictionary(o=>o.Id,o=>o.RuntimeSerialNumber);
                var keep = initial.Keys.Where(id=>doc.Objects.FindId(id).Geometry is Brep)
                    .ToDictionary(id=>id,id=>((Brep)doc.Objects.FindId(id).Geometry).DuplicateBrep());
                var preview = RunProbeScript(doc,program);
                var previewText = (string)((IDictionary<string,object>)preview)["output"];
                var ids = System.Text.RegularExpressions.Regex.Matches(previewText,@"key=(\w+)")
                    .Cast<System.Text.RegularExpressions.Match>().Select(x => x.Groups[1].Value).ToArray();
                var invalid = RunProbeScript(doc,program,new string[]{"apply","obsolete"}.Concat(ids).ToArray());
                var unchanged = initial.All(o => doc.Objects.FindId(o.Key).RuntimeSerialNumber == o.Value);
                var one = RunProbeScript(doc,program,"apply",ids.FirstOrDefault()??"missing");
                var applied = doc.Objects.GetObjectList(ObjectType.AnyObject).ToDictionary(o=>o.Id,o=>o.RuntimeSerialNumber);
                var retry = RunProbeScript(doc,program,"apply",ids.FirstOrDefault()??"missing");
                var retryClean = applied.All(o => doc.Objects.FindId(o.Key).RuntimeSerialNumber == o.Value);
                var recheck = RunProbeScript(doc,program);
                cases.Add(new {kind="batch",preview,invalid,unchanged,one,retry,retryClean,recheck,
                    identitiesKept = initial.Count==applied.Count && initial.Keys.All(applied.ContainsKey),
                    changed = applied.Count(o => !initial.ContainsKey(o.Key) || initial[o.Key] != o.Value)});
                var saved = applied.Where(o=>initial[o.Key]!=o.Value).Select(o=>o.Key).ToArray();
                // Restore the same pristine fixtures for the independent example below.
                foreach(var id in saved)
                    if (!doc.Objects.Replace(id,keep[id])) throw new Exception("Restore failed");
                foreach(var body in keep.Values) body.Dispose();
            }
            var sampleBody = ((Brep)doc.Objects.GetObjectList(ObjectType.AnyObject).First(o=>o.Geometry is Brep && ((Brep)o.Geometry).Faces.Count==22).Geometry).DuplicateBrep();
            var objects = doc.Objects.GetObjectList(ObjectType.AnyObject).ToDictionary(o=>o.Id,o=>o.RuntimeSerialNumber);
            var sample = File.ReadAllText(System.Environment.GetEnvironmentVariable("RHINO_TEST_EXAMPLE_PATH"));
            var edit = RunProbeScript(doc, @"
var before = profiles.Objects().Where(o => o.Geometry is Brep b && b.Faces.Count > 12)
    .ToDictionary(o => o.Id, o => o.Geometry.DataCRC(0));
" + sample);
            var current = doc.Objects.GetObjectList(ObjectType.AnyObject).ToDictionary(o=>o.Id,o=>o.RuntimeSerialNumber);
            var check = RunProbeScript(doc, File.ReadAllText(System.Environment.GetEnvironmentVariable("RHINO_TEST_SURVEY_PATH")));
            cases.Add(new {kind="skill_sample",edit,check,
                identitiesKept = objects.Count == current.Count && objects.Keys.All(current.ContainsKey),
                changed = current.Count(o => !objects.ContainsKey(o.Key) || objects[o.Key] != o.Value)});
            if (File.Exists(recovery))
            {
                // The geometry sample already ran. Verify a separate batch containing locks, shape
                // metadata and a changed member. Other candidates should remain available.
                var testAttr = doc.CreateDefaultAttributes();
                testAttr.Name = "original-copy";
                doc.Objects.AddBrep(sampleBody,testAttr);
                sampleBody.Dispose();
                var extra = RunProbeScript(doc, @"
var candidate = profiles.Objects().First(o=>o.Attributes.Name==""original-copy"");
var a=(Brep)candidate.Geometry;
var locked=doc.Objects.AddBrep(a);
doc.Objects.Lock(locked,true);
var meta=a.DuplicateBrep();
meta.SetUserString(""test"",""keep"");
doc.Objects.AddBrep(meta);
doc.Objects.AddBrep(a);
");
                var program = File.ReadAllText(recovery);
                var preview = RunProbeScript(doc,program);
                var key = System.Text.RegularExpressions.Regex.Match((string)((IDictionary<string,object>)preview)["output"],@"key=(\w+)").Groups[1].Value;
                var shifted = RunProbeScript(doc,@"
var candidate = profiles.Objects().First(o=>!o.IsLocked && o.Geometry is Brep b && b.Faces.Count==22 && !b.HasUserData);
var moved = candidate.Geometry.Duplicate();
moved.Translate(0,0,37);
doc.Objects.Replace(candidate.Id,(Brep)moved);");
                var beforeStale = doc.Objects.GetObjectList(ObjectType.AnyObject).ToDictionary(o=>o.Id,o=>o.RuntimeSerialNumber);
                var stale = RunProbeScript(doc,program,"apply",key);
                cases.Add(new {kind="change_detected",extra,preview,shifted,stale,unchanged=beforeStale.All(o=>doc.Objects.FindId(o.Key).RuntimeSerialNumber==o.Value)});
            }
            else sampleBody.Dispose();
        }
        using (var doc = RhinoDoc.CreateHeadless(null))
        {
            var check = RunProbeScript(doc, @"
var m = doc.Materials.Add();
var material = doc.Materials[m];
material.Name = ""Sample A"";
material.DiffuseColor = System.Drawing.Color.Coral;
if (!material.CommitChanges()) throw new Exception(""Could not prepare test material"");
var a = new Layer { Name=""Source"", Color=System.Drawing.Color.Teal, RenderMaterialIndex=m };
var first = doc.Layers.Add(a);
var second = doc.Layers.Add(new Layer { Name=""Target"", Color=System.Drawing.Color.DarkRed });
var attrs = doc.CreateDefaultAttributes();
attrs.LayerIndex = first;
var id = doc.Objects.AddPoint(Point3d.Origin,attrs);
var obj = doc.Objects.FindId(id);
var beforeCount = doc.Materials.Count;
var before = profiles.Appearance(obj);
if (before.DrawArgb != a.Color.ToArgb() || before.MaterialName!=""Sample A"" ||
    before.DiffuseArgb!=System.Drawing.Color.Coral.ToArgb() || beforeCount!=doc.Materials.Count)
    throw new Exception(""Unresolved layer defaults ""+before);
var explicitAttrs = obj.Attributes.Duplicate();
explicitAttrs.ColorSource = ObjectColorSource.ColorFromObject;
explicitAttrs.ObjectColor = System.Drawing.Color.Teal;
explicitAttrs.MaterialSource = ObjectMaterialSource.MaterialFromObject;
explicitAttrs.MaterialIndex = m;
explicitAttrs.LayerIndex = second;
if (!doc.Objects.ModifyAttributes(id,explicitAttrs,true)) throw new Exception(""Could not edit"");
var moved = profiles.Appearance(doc.Objects.FindId(id));
if (moved.DrawArgb!=before.DrawArgb || moved.MaterialName!=before.MaterialName ||
    moved.DiffuseArgb!=before.DiffuseArgb) throw new Exception(""Unresolved explicit material ""+moved);
var plain = doc.Objects.AddPoint(new Point3d(9,8,7));
var reference = profiles.Appearance(doc.Objects.FindId(plain));
if(reference.DrawArgb!=doc.Layers[doc.Layers.CurrentLayerIndex].Color.ToArgb())
    throw new Exception(""Unresolved default"");
output.Append(""layer, object, default"");
");
            var context = contextConstructor.Invoke(new object[] { doc, null, null, .001, .017,
                doc.ModelUnitSystem, "sdk-material", CancellationToken.None });
            var visible = doc.Objects.GetObjectList(ObjectType.Point)
                .FirstOrDefault(o => o.Attributes.MaterialSource == ObjectMaterialSource.MaterialFromObject);
            var receipt = visible == null ? null : InvokeCommand(context, "ObjectAttributesCommands",
                "Get", Json(new {id=visible.Id.ToString("D")}));
            cases.Add(new {kind="appearance", check, receipt});
        }
    }
}
