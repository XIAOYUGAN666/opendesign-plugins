# Model Changes

Read the currently paired model and the committed baseline supplied from the paired Grasshopper definition or an already verified complete transfer of that exact snapshot. Reload native identities and metadata before diffing. Resolve each structural object to its physical component or joint. For a member set, validate membership, A-to-B order, start and end, and section and orientation across the complete set. If the baseline cannot be obtained, return the observed current RFEM scope and report that the difference cannot yet be verified.

For each change in rfem_changes emit its physical ID, property, baseline value, actual value, units and frame, native object references, applicable held constraints, and the source and current revisions. Group coordinated edits to a shared node or family under the affected joints and members. Preserve the signed offset convention. Use approved tools to extract the observed values, including values written manually.

Classify the change as a physical building change, an analysis-only change, or a conflict. Physical changes include supported section dimensions, measured alignment, member position or orientation, and physical material or construction changes with an identified building parameter. Analysis-only examples include releases, support freedoms and load representation with no physical change. Conflicts include inconsistent values across segments, unresolved identity, concurrent edits to the same field, and unsupported changes to physical topology.

Return the confirmed physical list to the building role, together with readback receipts. Report structural-only changes separately. Retain conflicts with the evidence needed for a decision. When repeating a read, compare the current native state to the published baseline and recognize already synchronized changes. Save and verify actual native edits before recording a new shared baseline.

### Compare a measured multi-segment member

Use the structural-modeling native read method to obtain the reference and current fields. Resolve every current native ID from the saved ordered mapping. Do not infer adjacent IDs. Use the installed section definition or verified section properties for the physical depth. The example below is a comparison fragment for one uniform member, after pair, revision, ordered segment coverage and units have been verified. In this example the current section depths have already been normalized to millimetres.

    expected_members = [17, 18]
    actual_depths_mm = [(17, 280), (18, 280)]
    baseline_depth_mm = 240
    if [member for member, depth in actual_depths_mm] != expected_members:
        raise ValueError("Native segment coverage or A-to-B order is wrong.")
    depth = actual_depths_mm[0][1]
    if any(abs(value - depth) > tolerance_mm for member, value in actual_depths_mm):
        print("conflict", component_id, "section.depth", actual_depths_mm)
    elif abs(depth - baseline_depth_mm) > tolerance_mm:
        print("physical", component_id, "section.depth", baseline_depth_mm,
              depth, "mm", expected_members)

Supply component_id and tolerance_mm from the verified pair. Emit rfem_changes with the measured before and after values, units, frame, requested source and baseline revisions, and native refs. Keep release-only and support-only changes in their analysis scope. For a physically variable section, compare the ordered section stations defined by that member's actual mapping. Existing geometry, shared reference changes and incompatible held conditions require the project-specific checks in this skill.

### Choose the next action

For a read-only request, complete with the verified difference list and evidence. For an authorized return, send confirmed physical fields to the building role with source and baseline revisions. Retain analysis-only changes and conflicted records in the report. Read the saved RFEM state before it can support a new common baseline. If the building reports a shared-parameter change, unmapped field or different current value, retain the earlier baseline for any uncommitted group until the owners reconcile it.

For each blocked physical difference distinguish a missing generator or binding, an unresolved design decision and a genuine conflicting edit. Reconcile changed segmentation and new, merged or retired objects by lineage before comparison. The building side may add a supported local rule. Do not apply an average segment value or silently remove objects. Describe only the observed changes. Their author or cause needs independent evidence.

## Selected revision

Export the retained values of the accepted analysis or optimization result. Match the last committed building revision, even when the optimizer started before an intermediate building delivery. Distinguish trial, applied, saved, reopened and paired states. Include old and new host, piece lineage, local convention, units and reason. Do not advance the common baseline on preview, isolated solver success or partial persistence.

## Scope of a commit

Preview a conflicted batch by default. A separately authorized group may advance only if its dependencies are independent and both sides can persist and read a verified group receipt. Keep the last whole-pair marker until all scopes agree. For the next comparison prefer the committed group values and revisions for covered fields. Uncommitted groups inherit the earlier common values. If scoped history cannot be retained, do not partially publish.
