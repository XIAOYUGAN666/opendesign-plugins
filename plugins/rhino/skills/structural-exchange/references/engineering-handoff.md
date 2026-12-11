# Engineering Handoff

Emit building_handoff for the verified Rhino and Grasshopper revision. Include the persistent pair, packet identity, batch coverage and stable physical and piece IDs. Emit one record per physical component and one per real junction or boundary. State the coordinate frame, unit system, transform, tolerance, model identity and source revision. Supply directed line or curve geometry with section and material evidence. For surfaces include boundary, plane or surface geometry, thickness and intended structural participation.

For each junction record the reason for connection, contact geometry, analysis reference position, participating component IDs, ends or stations from A, and the offset between physical and analysis positions. Store load transfer, end releases or stiffness, and support freedoms as distinct decisions. Identify the evidence and the adopted idealization. Explicit values include zero offset, continuity, a free end and an architectural-only surface. Keep observations, adopted values and unresolved decisions distinct. The receiving RFEM role resolves the analytical idealization that the verified building evidence supports. Supply only resolved values to the write phase. Gather consequential missing terms by construction family.

For an engineering update, verify the model pair and baseline. Resolve each accepted change to the physical ID, parameter key, prior value, units, frame and required holding conditions. Group coordinated edits to shared joints. Re-evaluate all declared dependents and attest unchanged constraints. Flag conflicting edits to the same field and changes without an editable parameter or valid mapping. Save the paired model receipts and the common revision only after reading both sides back.

### Exchange packet and receiver check

Keep the existing record format and identifiers. Provide the record kind, packet identity, persistent pair ID, source model and revision, units, coordinate basis and coverage. When using multiple batches, send the same source revision, declared total record counts, part index and total number of parts with every batch. Fit each message, including its header, within the installed collaboration tool's input limit. The receiver reconciles covered component and junction IDs and verifies the artifact reference or exact payload before interpreting it. A role receiving a partial batch set can prepare independent work and requests the missing data by ID or part. A fresh source revision invalidates unverified pages of the earlier source.

### Read the building's stored exchange data

For object UserText, use get_object_attributes(id=...) with the bound Rhino target. For document-level exchange data, adapt this guarded read to execute_rhinocommon_csharp_code with the current rhino_target. The inputs below are illustrative.

    uint documentSerial = 42;
    string key = "OD.RFEMHandoff";
    int offset = 0;
    int pageSize = 8000;

    if (doc.RuntimeSerialNumber != documentSerial)
        throw new InvalidOperationException("The Rhino document changed.");
    if (string.IsNullOrWhiteSpace(key) || offset < 0 || pageSize < 1 || pageSize > 12000)
        throw new ArgumentException("Supply an exact document key and a bounded page.");
    var value = doc.Strings.GetValue(key);
    if (value == null || offset > value.Length)
        throw new InvalidOperationException("The document key or page is missing.");

    int count = Math.Min(pageSize, value.Length - offset);
    output.AppendLine($"length={value.Length} offset={offset} next={offset + count}");
    output.Append(value.Substring(offset, count));

Use the returned length and next offset until coverage is complete. Validate the assembled data using its actual stored format. Read the revision marker before the first page and again after the last page. If it changed, reread the current revision. Missing data, invalid format and absent coverage remain explicit.
