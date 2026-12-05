# Return to the Building

1. Bind the paired Rhino and Grasshopper targets. Read the persisted pair, common building and RFEM revisions, physical-ID map, and actual editable values. Verify that the change packet belongs to this pair and baseline. Treat document or instance handles as current addresses.
2. Compare each changed field with the baseline and the current building value. Process confirmed physical changes by component or joint ID and the declared parameter key. A change set may include section width or depth, tube diameter or thickness, location, axis shape, orientation, physical material, or an attachment interface. Group changes at shared joints or shared constraints.
3. Establish what must stay fixed: axis, top level, bearing face, opening or another declared reference. Keep the architectural placement and analytical reference distinct. If the changes would violate a held condition, differ between segments, conflict with a building edit, or cannot be mapped to an editable parameter, return the source and current values and the decision needed. Apply independent confirmed groups when authorized.
4. Delegate actual parameter edits and solve verification to the Parametric Modeling skill. Check the old and new inputs, the resulting geometry, continuous axis or reference shape, all declared dependents, and held values. Publish the affected pieces to the same Rhino target using the verified solution. Return the applied IDs and native readbacks. Record analysis-only changes without a geometry edit.
5. Save the native artifacts using their current authorized targets. Promote the common baseline only when the applicable native success and readback receipts agree. If a save or write has an unknown result, read actual native and saved states. Finish the incomplete stage, reconcile a concurrent edit, or locate the saved baseline. Replaying an already applied change must preserve object identities and produce the same measured evidence.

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

Check the pair and the applicable saved and readback receipts before advancing the marker. Write and verify the exchange payload before committing the common marker. A matching replacement is an acknowledged replay. A changed prior value is a conflict. After interruption, reconcile actual keys and native state. Restore a prior value only if the value still belongs to the interrupted change and recovery is authorized. Save the intended Rhino document via the admitted native save tool.
