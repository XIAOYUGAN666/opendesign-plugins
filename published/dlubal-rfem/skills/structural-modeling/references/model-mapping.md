# Model Mapping

Bind the intended RFEM target with its current native model handle. For paired work, check the supplied pair identity independently. Confirm global positive Z up in the empty model before creating topology. Apply the agreed coordinate transform and units exactly once. Keep world and member-local directions explicit. Save an upright view with the adopted opening convention and check foundation and roof elevation independently.

Create materials compatible with the specified grade and behavior. Establish cross-sections from measured or confirmed profiles, dimensions and assigned materials. Preserve width and depth orientation relative to the directed A-to-B axis. Match member type to adopted behavior. Use native lines or compatible native curves with the recorded geometry, including control and knot data when required by the curve type. Supply the necessary surface boundary, thickness and role for structural stiffness or load transfer. Preserve architectural-only objects on the building side.

Select a junction representation from its physical behavior.

- For an end-to-end connection, use a common analysis node when the members meet at that reference position. Assign continuity, releases or stiffness to individual participating ends.
- For a branch at a continuous host, place a native node on the host using the verified station or location supported by the installed API. Verify the branch endpoint and host membership.
- When continuous members cross, preserve the intended moment transfer in each direction. Where the native topology requires segmentation at the real junction, retain physical membership and ordered segments. Use a scissor hinge only when it represents the adopted interaction and verify its assigned axes, releases and member sets.
- At a crossing without transfer, keep the required members independent. For offset physical construction, record reference location and physical contact, then apply the adopted signed eccentricity in the correct frame and at the correct end or member.
- At boundaries, record each applicable support freedom or stiffness and the support reference system. Use actual connection evidence or an authorized idealization.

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

Read back the new model GUID and actual axis before appending any batch. Record a missing axis or project pairing explicitly. Use the bounded object tools for later changes.
