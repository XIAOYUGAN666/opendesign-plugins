# Edit and Verify

Bind the intended RFEM model with its current native handle. For a new target verify the empty model's global orientation before creating geometry. For an existing target confirm the observed frame and dependent objects. A section or material may be shared: read every assigned object before changing it. Limit a one-member edit to that member and its approved dependents. Compare old and intended absolute values in the same units and frame.

Prefer the admitted typed operations where they represent the request. For a native operation outside those fields, check the installed SDK declaration with inspect_rfem_api and use the admitted run_rfem_script entry. Use the inline read, guarded write and save examples when the task needs a native script. Pass the bound model handle and validated inputs. After a timeout or ambiguous result, query the original execution using get_rfem_execution, then read the actual objects before submitting the missing part of a batch.

Read back actual fields based on the change. For geometry, check node and axis coordinates, A-to-B order, section orientation and offsets. For boundaries and topology, check dependent object references and each applicable release and support degree of freedom. For a saved deliverable, verify the intended native target and persisted fields. Check the opening view independently from the model coordinates.

Return native identity, units, old and new values, relevant affected and held fields, native object references, evidence for adopted assumptions, save status and verification limits.

### Read native model fields in bounded batches

Use inspect_rfem_api to confirm the installed names and field shapes. Prepare native selectors and call run_rfem_script with the verified current model_guid. This example checks row type, number and parent, and returns only the requested values.

    selectors = [
        ("structure_core", "Node", 17, {}, ("coordinate_1", "coordinate_2", "coordinate_3")),
        ("structure_core", "Member", 8, {}, ("line", "cross_section_start")),
    ]
    if not selectors or len(selectors) > 100:
        raise ValueError("Supply one to 100 verified selectors.")
    requests = [
        getattr(getattr(rfem, category), kind)(no=number, **parents)
        for category, kind, number, parents, fields in selectors
    ]
    rows = app.get_object_list(requests)
    if len(rows) != len(selectors):
        raise RuntimeError("Native readback coverage did not match the request.")
    for row, request, selector in zip(rows, requests, selectors):
        category, kind, number, parents, fields = selector
        if type(row) is not type(request) or row.no != number:
            raise RuntimeError("Native identity did not match the request.")
        if any(getattr(row, key) != value for key, value in parents.items()):
            raise RuntimeError("Native parent did not match the request.")
        print(kind, number, [(field, str(getattr(row, field))) for field in fields])

Include parent fields where the object is scoped to a parent. Check reported coverage and actual native identities. Preserve verified units, reference frame and sign. Adapt the returned value representation to the fields the current task compares. If the order or coverage differs, read the missing or ambiguous identity explicitly before accepting results.

### Resume a dependency-ordered write

For an existing model, bind the verified current model_guid on run_rfem_script. In a paired exchange, pass and verify the stored pair comment. In this example nodes 17 and 18 have already been read and found compatible. The code implements identity and field checks for one line with two defining nodes. Extend the same method to a bounded dependency batch with the installed fields, including actual parent identity where applicable.

    if pair_comment and app.get_base_data().main.comment != pair_comment:
        raise ValueError("The current model does not match the verified pair.")

    number = 16
    wanted_nodes = [17, 18]
    line_type = rfem.ObjectType.Value("OBJECT_TYPE_LINE")
    request = rfem.structure_core.Line(no=number)
    existing_ids = {
        (row.object_type, row.no, row.parent_no)
        for row in app.get_object_id_list().object_id
    }

    def check_line_readback():
        rows = app.get_object_list([request])
        if len(rows) != 1 or type(rows[0]) is not type(request) or rows[0].no != number:
            raise RuntimeError("Line readback identity or coverage differs.")
        actual_nodes = list(rows[0].definition_nodes)
        if actual_nodes != wanted_nodes:
            raise ValueError(f"Line {number}: expected {wanted_nodes}, observed {actual_nodes}.")

    if (line_type, number, 0) in existing_ids:
        check_line_readback()
        print("reused", number)
    else:
        missing = rfem.structure_core.Line(no=number, definition_nodes=wanted_nodes)
        app.create_object_list([missing], skip_invalid_attributes=False)
        check_line_readback()
        print("created", number)

For a batch, classify actual objects as matching, conflicting, or missing before writing. Report conflicts with the actual fields and defer affected writes. Create only missing rows with verified dependencies. Compare the applicable actual fields afterward. After uncertain execution, query get_rfem_execution and read the retained objects before submitting the remaining rows.

### Save and read back the requested RFEM model

Use the admitted native route for the intended .rf6 target. Check the installed save and reopen methods through inspect_rfem_api. The in-place example below is for a bound model with an already verified native destination, with model-only save options when the requested scope allows them. For an existing model with results or mesh that must be preserved, confirm the appropriate options before saving. Bind the actual model GUID on run_rfem_script. A pair comment is supplied only for paired work.

    if pair_comment and app.get_base_data().main.comment != pair_comment:
        raise ValueError("The current model does not match the verified pair.")
    app.save_model(results=False, fe_mesh=False, printout_reports=False)
    print("Save requested for the verified native target.")

Use the original execution ID to check the save operation. For a first save or reopen, use a currently admitted destination route if its target identity has been verified. When the current tool surface cannot resolve the destination, have the user save or open the exact file in RFEM, then bind the resulting current model GUID and verify its identity, saved revision, pair metadata and key native fields. Record whether verification was made against the open model or a file reopened from disk. Without save or reopen evidence, report the corresponding stage as pending. Keep project-relative Rhino tool locators out of RFEM script path arguments.
