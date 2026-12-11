# Model Mapping

Bind the intended RFEM target with its current native model handle. For paired work, check the supplied pair identity independently. Confirm global positive Z up in the empty model before creating topology. Apply the agreed coordinate transform and units exactly once. Keep world and member-local directions explicit. Save an upright view with the adopted opening convention and check foundation and roof elevation independently.

Create materials compatible with the specified grade and behavior. Establish cross-sections from measured or confirmed profiles, dimensions and assigned materials. Preserve width and depth orientation relative to the directed A-to-B axis. Match member type to adopted behavior. Use native lines or compatible native curves with the recorded geometry, including control and knot data when required by the curve type. Supply the necessary surface boundary, thickness and role for structural stiffness or load transfer. Preserve architectural-only objects on the building side.

Group junctions by their physical behavior:

- End-to-end connection: use a common analysis node when the members meet at that reference position. Assign continuity, releases or stiffness to individual participating ends.
- Branch at a continuous host: place a native node on the host using the verified station or location supported by the installed API. Verify the branch endpoint and host membership.
- Crossing continuous members: preserve the intended moment transfer in each direction. Where the native topology requires segmentation at the real junction, retain physical membership and ordered segments. Use a scissor hinge only when it represents the adopted interaction and verify its assigned axes, releases and member sets.
- Geometric crossing without transfer: keep the required members independent. For offset physical construction, record reference location and physical contact, then apply the adopted signed eccentricity in the correct frame and at the correct end or member.
- Boundaries: record each applicable support freedom or stiffness and the support reference system. Use actual connection evidence or an authorized idealization.

Plan native dependencies before writing. Establish material and section references, referenced coordinates and curves, members and hosted topology, surface boundaries and surfaces, then associated releases, eccentricities, supports and member sets, as required by the installed schema. Use staged creation or update where a host and its station depend on each other. For straight continuous hosts, a verified collinear native line can use explicitly shared coordinate nodes when it preserves the adopted topology. Detect unresolved cycles before writing.

Use the typed initialization operation where it covers the task. Use the examples in this reference and Edit and Verify through the admitted RFEM tools for project-specific steps. Check object identity and counts at each stage. Read back representative geometry and every required decision field, including local orientation and signed offset, with bounded queries. Return actual native IDs, ordered segment and junction references, and the verified saved revision. The exchange skill adds cross-model mapping for paired work.

### Start a native model with positive Z up

For a new model with a verified first batch supported by write_rfem_model, pass z_axis="up" and that dependency-ordered batch. The tool requires at least one object. The example is a single independently verified starting node in SDK SI units.

    {
      "model_name": "Working Structure",
      "z_axis": "up",
      "objects": [
        {"kind": "Node", "no": 1, "fields": {"coordinate_1": 0.0, "coordinate_2": 0.0, "coordinate_3": 0.0}}
      ]
    }

Supply a caller-owned execution ID on the actual tool call when dispatching this batch. Use the original execution ID and the returned model identity to establish the outcome before adding any next batch. Supply approved project values in place of the example. Keep the orientation of the opening view as a separate verification.

If the requested operation must start from an empty model, use run_rfem_script with the admitted create route and this short example. For an already bound target, inspect its actual base data first. An existing incompatible populated model requires reconciliation of coordinates. When this is a paired exchange, record its pair identity in the approved metadata, then reread it on the same model_guid. Initialize the coordinate convention before geometry.

    app.create_model(name=model_name)
    base = app.get_base_data()
    expected = rfem.BaseData.GeneralSettings.GLOBAL_AXES_ORIENTATION_ZUP
    base.general_settings.global_axes_orientation = expected
    if pair_comment:
        base.main.comment = pair_comment
    app.set_base_data(base_data=base)
    actual = app.get_base_data()
    if actual.general_settings.global_axes_orientation != expected:
        raise RuntimeError("The new model did not retain positive Z up.")
    if pair_comment and actual.main.comment != pair_comment:
        raise RuntimeError("The new model did not retain its pairing identity.")

Fill model_name with the authorized name and pair_comment with verified pairing metadata, or an empty string for an independent model. For a new model already created by the typed tool, bind its returned model_guid and apply the metadata-only part where requested. Keep existing unrelated metadata.
