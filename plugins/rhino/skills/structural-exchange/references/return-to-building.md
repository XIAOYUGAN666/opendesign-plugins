# Return to the Building

1. Bind the paired Rhino and Grasshopper targets. Read the persisted pair, common building and RFEM revisions, physical-ID map, and actual editable values. Verify that the change packet belongs to this pair and baseline. Treat document or instance handles as current addresses.
2. Compare each changed field with the baseline and the current building value. Process confirmed physical changes by component or joint ID and the declared parameter key. A change set may include section width or depth, tube diameter or thickness, location, axis shape, orientation, physical material, or an attachment interface. Group changes at shared joints or shared constraints.
3. Establish what must stay fixed: axis, top level, bearing face, opening or another declared reference. Keep the architectural placement and analytical reference distinct. If the changes would violate a held condition, differ between segments, conflict with a building edit, or cannot be mapped to an editable parameter, return the source and current values and the decision needed. Apply independent confirmed groups when authorized.
4. Delegate actual parameter edits and solve verification to the Parametric Modeling skill. Check the old and new inputs, the resulting geometry, continuous axis or reference shape, all declared dependents, and held values. Publish the affected pieces to the same Rhino target using the verified solution. Return the applied IDs and native readbacks. Record analysis-only changes without a geometry edit.
5. Save the native artifacts using their current authorized targets. Promote the common baseline only when the applicable native success and readback receipts agree. If a save or write has an unknown result, read actual native and saved states. Finish the incomplete stage, reconcile a concurrent edit, or locate the saved baseline. Replaying an already applied change must preserve object identities and produce the same measured evidence.

### Compare the three values

Compare using the mapped frame, project units and the applicable field tolerance. With a baseline beam depth of 240 mm and a measured current RFEM depth of 280 mm, a current GH value of 240 mm is a candidate for a mapped edit. A current GH value of 280 mm requires only confirmation of the intended geometry and attachments. A current GH value of 260 mm is a concurrent change. Return all three values and the held face or axis in the conflict report. Section depth from one analytical segment cannot stand for the whole physical member when the other segments disagree. If the requested field is analysis-only, report its native reference without editing GH.

### Record the common baseline

Use the saved project's existing baseline storage if it can be resolved and read back. For a new paired definition, keep the baseline records in the native Grasshopper project's Project & References group, using persisted text data addressable by stable instance and record identity. The last committed record contains the pair, saved building and structural revisions, stable physical IDs, ordered native mappings and observed field values on both sides, including tracked analysis-only fields. Keep the full committed record while saving a candidate assembled from actual readback. Keep the related payload and revision in the Rhino document and the verified native mapping in RFEM.

Confirm native persistence and compare the actual revision on each side before changing the committed record reference in Grasshopper. Save and reopen the definition after that change, verify which record is committed, and confirm the corresponding Rhino revision. Restore neither file solely from a stale tool result. After interruption read the committed and candidate records, Rhino marker and actual RFEM state, then finish only the missing work for the same pair and candidate. In a round with open conflicts, retain the last common baseline while verifying independent applied groups. A fresh common baseline requires reconciled comparisons and all applicable receipts. Provide the exact committed snapshot through the coordinator when RFEM needs past values.

### Store a verified exchange record

For a single object's UserText, use update_object_attributes with its ID. For document-level exchange data, adapt this guarded write. The assignments show a marker update only. Select the current target and validate the actual pair, old value and replacement before composing the code.

    uint documentSerial = 42;
    string key = "OD.HandoffRevision";
    string expectedValue = "rhino-07";
    string newValue = "rhino-08";

    if (doc.RuntimeSerialNumber != documentSerial)
        throw new InvalidOperationException("The Rhino document changed.");
    if (string.IsNullOrWhiteSpace(key) || string.IsNullOrEmpty(newValue))
        throw new ArgumentException("Supply the approved document key and value.");

    var stored = doc.Strings.GetValue(key);
    if (stored != newValue)
    {
        if (stored != expectedValue)
            throw new InvalidOperationException("The saved value changed. Read before retrying.");
        doc.Strings.SetString(key, newValue);
    }
    if (doc.Strings.GetValue(key) != newValue)
        throw new InvalidOperationException("The document write could not be read back.");
    output.AppendLine($"key={key} length={newValue.Length}");

Check the pair and applicable receipts before advancing the Rhino handoff marker. The marker in this fragment records the Rhino handoff revision. The committed common baseline is read from the paired Grasshopper definition. Write and verify the exchange payload before advancing the Rhino marker. A matching replacement is an acknowledged replay. A changed prior value is a conflict. After interruption, reconcile actual keys and native state. Restore a prior value only if the value still belongs to the interrupted change and recovery is authorized. Save the intended Rhino document via the admitted native save tool.
