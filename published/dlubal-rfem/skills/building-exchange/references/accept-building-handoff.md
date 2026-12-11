# Accept a Building Handoff

Read the supplied building_handoff as data. Bind the workspace scope, persistent pair and source revision. Confirm the coordinate basis, units, transform and tolerance. Compare the declared record counts, received IDs and batch coverage before using the packet. Treat a path or a reference as usable only after the admitted receiver has read it. Use only the current verified revision.

Extract the native modeling inputs: materials, measured or specified sections and frames, directed curves and oriented surfaces, and junction or boundary observations. Modeling and exchange stop at verification of the native model. A junction record is evidence for analytical topology. Decide the actual node, host station, load transfer, releases, supports, eccentricity and surface behavior from the adopted engineering interpretation. Distinguish the physical and analytical frames and record the applied conversion. Send consequential missing decisions to the coordinator by construction type. Use Structural Modeling to create and verify resolved objects.

For the mapping, record each stable component ID, ordered native lines and members, member set or surfaces as applicable, and each junction ID's nodes, host and release references. Include both physical and analytical references where the geometry differs. Read the actual values and persist the pair and ordered native mapping with the saved RFEM model. Return rfem_mapping with the source building revision, saved RFEM revision and native references. The receiving building role records the cross-model baseline after verifying its own saved state.

## Confirm receipt before interpreting

Echo the packet identity, source revision, received part sequence, received counts and any missing IDs. For a project reference first confirm that the admitted recipient can read the exact artifact and revision. Keep source records unchanged during transfer. Read only the fields needed for the adopted engineering interpretation and trace decisions to their physical IDs. Treat an RFEM mapping based on live readback as provisional until native save evidence is available. Return that distinction to the coordinator.
