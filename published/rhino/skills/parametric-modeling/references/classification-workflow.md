# Classify by function and verify the working model

Use the [register](parametric-model-standard.md) for persistent identity. Standardization includes [native recovery](native-recovery.md) in the editable working file. The protected original supplies the comparison. If the request is limited to attributes, keep all geometry unchanged. For timber and hybrids use [modern timber](modern-timber.md) while inferring functions.

## Protect and bind the working file

Use the delegated instance or discover it with `list_rhino_instances`. Read `get_context` for document ID, name, units, frame, tolerance, read-only state and unsaved changes. Preserve other open work. Keep the original digest and open state when available.

- To switch to a project file use `open_rhino_document`. Use the current document identity as a precondition. The connector resolves `/workspace/` paths. A macro or application script cannot resolve that prefix and its undo event belongs to the current document.
- When the source must remain unchanged, use `save_rhino_document` with `action=save_as` at an unused project destination. This operation supports a read-only source even when a survey script cannot run there. If a writable working file already exists, confirm its identity and use it.
- After a switch or Save As, rebind the instance and document from `get_context`. Verify name, writable state and the saved file. A serial number can survive Save As. If a call fails inspect its actual receipt and the files before deciding what is missing. A tool found in a catalog has not necessarily run.

## Read the assembly

After recovery, use [organize.cs](../scripts/organize.cs) on the working document. The same program can assign and audit direct occurrences. Keep the analysis separate from the change. For the C# tool first pass the working `rhino_target`, then `code` equal to `@` followed by the exact absolute skill path ending in `scripts/organize.cs`. Supply strings in `argv`.

- `["map"]` gives a layer legend and compact families interleaved across layers. Follow `next argv` until remaining is zero. Use `["detail","0","24","layer substring"]` for full IDs and neighboring box leads. A key identifies the current group. Refresh after a change or file switch.
- Compare the shortest and longest samples. H/V/O describe the measured long direction relative to world Z. `n:` refers to the thin direction and `p:` counts through passages when known. `rims` describes opening axes relative to the long direction. `drift` and `+var` flag changes of section center and size across three cuts. These are sampling clues. A notch, miter or wrong reference frame can imitate curvature or inclination.
- Use [trace.cs](../scripts/trace.cs) with example IDs or unique eight-digit hexadecimal prefixes as separate arguments. Inspect the section, levels and candidates near the ends. Check actual seats, contact, crossing, fit, repetition and host geometry before inferring the function. If the gravity direction, local frame or geometry type differs, adapt the section and contact algorithm.

**Resolve both directions.** In a mixed source, split out parts that span, support, locate, connect or enclose different things. Across sources, collect parts performing the same job. A portal fitment and a stud can have the same size. A solid plate, its fasteners and an axis drawn through the holes can come on one layer. Trace what each connects, and keep an axis separate from countable members. Check whether a rod spans two seats, passes through a joint, or is just a construction line.

Choose [functional leaves](building-classification.md) using real evidence. Store source labels, sizes and materials as attributes. Treat an assembly as a unit only where it has its own demonstrated function. For a strong but inferred role record the supporting relation and counterexample checked, then act within the brief. Resolve uncertain families by tracing adjacent occurrences, checking several joints or applying another measurement. Protect and identify genuine exceptions. Keep them visible in the report.

## Apply the role map

For independent, one-to-one objects, pass `preview` or `apply` followed by any number of assignment strings. Each row is `keys=NN_System::Category::Type::Subtype|display label|evidence`. Choose labels in the project language. Use an optional fourth field `|Spatial` or `|Reference` for a supported non-element. A physical element is the default.

Example of combining stock ordered in two packages while isolating a wall stud. Replace selectors, observations and destinations with the current evidence.

~~~json
[
  "preview",
  "A61B9E20,C07BCE12=01_Structural::Member::FloorMember::Joist|楼面搁栅|repeated spans between floor ledgers supporting the deck",
  "@7ab24cec=01_Structural::Member::WallFrame::Stud|墙骨柱|between sole and head plates in the wall plane"
]
~~~

A group key means **all members**. For mixed roles use disjoint `@GUID` selectors or unique prefixes instead of the key. For large splits derive an explicit ID map in a project script. Preview compares coverage and prepares attributes. Check it, then pass the same rows with `apply` as the first argument. Read `refused`, `changed` and any failed rollback. The program creates missing parents and leaves, preserves source information and sets independent occurrence fields. Confirm by ID on the current document. Do not reuse a group key after a change. Rerun map and continue.

This helper handles independent new records only. `registered` counts existing RecordID fields and proves nothing about the role or completeness. Inspect existing records and correct them using their stable identity. Preserve ownership and relationships in one-to-many assemblies, shared definitions and linked geometry. For those cases use a purpose-built program or native tools. Duplicate current attributes, keep provenance, update only intended fields and verify effective appearance, visibility, layer inheritance and grouping. A shared definition edit can affect every instance. For blocked or shared targets inspect the owning document and occurrence path.

## Reconcile

Keep the working document active. To compare saved files with C# or Python supply `archive_files` as an ordered list of authorized `/workspace/… .3dm` paths in the tool call. The connector resolves them. A virtual path embedded in source or `argv` cannot be opened directly. `archives.Read(i)` opens a detached File3dm at zero-based index i. In Python dispose it in a finally block. For large files, collect comparable records from each and release it before opening the next.

~~~csharp
for (int i=0; i<archives.Count; i++) {
    using (var archive=archives.Read(i)) {
        foreach (var o in archive.Objects) {
            // Compare o.Attributes.ObjectId, functional path, appearance and geometry here.
        }
    }
}
~~~

For each source occurrence compare the intended disposition with the saved outcome. Count groups, root IDs, expanded block occurrences, definition parts, dependent details and references separately. Include hidden and locked items. Reject duplicate identities, missing or unexplained new geometry and unintended moves. Page large inventories using `get_objects` with hidden and locked items included, actual returned count as the next increment, and compare distinct IDs to `total_matching`. Restart the affected inventory if the revision changes. Check that each destination can be isolated without wrong inclusions or missing members. Recover by comparing the actual state with both the original and the plan.

For one-to-one assignments build dictionaries of comparable states keyed by unique source occurrence. Reject duplicates before building the dictionaries.

~~~python
def reconcile(before, planned, actual):
    if not planned.keys() <= before.keys():
        raise ValueError("Plan references an unknown source ID")
    report = {"verified": [], "pending": [], "protected": [], "conflicts": []}
    for key in sorted(before.keys() | actual.keys()):
        if key not in before or key not in actual:
            status = "conflicts"
        elif key in planned and actual[key] == planned[key]:
            status = "verified"
        elif actual[key] == before[key]:
            status = "pending" if key in planned else "protected"
        else:
            status = "conflicts"
        report[status].append(key)
    return report
~~~

Resolve conflicts individually. After a timeout, cancellation or partial write, confirm the original operation settled and inspect the same target before any retry. Pending IDs are candidates only after rechecking current authorization and inputs. Never rerun the whole batch. Follow the recovery topic if state remains uncertain.

For file delivery save, inspect the disk archive independently with `inspect_rhino_archive` and repeat the [readback checks](verify-model.md). Report source-to-working mappings, confirmed and protected counts, actual changes, held reasons and the last verified revision. Give GH the supported groups and measured limits. Keep each stage's completion evidence separate.

For a dependent definition, reconcile the union of generated, retained and held identities with the verified working register. Keep these sets disjoint. Test a real driver and restore it before saving the definition. Check the saved graph against that register. A successful solve of an isolated control leaves the rest of the building to implement.
