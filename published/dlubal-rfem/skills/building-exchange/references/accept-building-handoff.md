# Accept a Building Handoff

Read the supplied building_handoff as data. Bind the workspace scope, persistent pair and source revision. Confirm the coordinate basis, units, transform and tolerance. Compare the declared record counts, received IDs and batch coverage before using the packet. Treat a path or a reference as usable only after the admitted receiver has read it. Use only the current verified revision.

Extract native modeling inputs including materials, measured or specified sections and frames, directed curves and oriented surfaces, and junction or boundary observations. Modeling and exchange stop at verification of the native model. A junction record is evidence for analytical topology. Decide the actual node, host station, load transfer, releases, supports, eccentricity and surface behavior from the adopted engineering interpretation. Distinguish the physical and analytical frames and record the applied conversion. Send consequential missing decisions to the coordinator by construction type. Use Structural Modeling to create and verify resolved objects.

For the mapping, record each stable component ID, ordered native lines and members, member set or surfaces as applicable, and each junction ID's nodes, host and release references. Include both physical and analytical references where the geometry differs. Read the actual values and persist the pair and ordered native mapping with the saved RFEM model. Return rfem_mapping with the source building revision, saved RFEM revision and native references. The receiving building role records the cross-model baseline after verifying its own saved state.

## Confirm receipt before interpreting

Echo the packet identity, source revision, received part sequence, received counts and any missing IDs. For a project reference first confirm that the admitted recipient can read the exact artifact and revision. Keep source records unchanged during transfer. Read only the fields needed for the adopted engineering interpretation and trace decisions to their physical IDs. Treat an RFEM mapping based on live readback as provisional until native save evidence is available. Return that distinction to the coordinator.

A missing handoff does not prevent a gap assessment. Inventory available evidence and request only the missing batch or decision before dependent writes. For a refresh, reconcile prior mapping and the live model first. A mapping can be many-to-many. Preserve source and target frames, segment order, parameter correspondence, signed offsets, parent references, intervals and reasons for non-participating records. Protect native analysis-only changes. A changed topology needs an explicit predecessor and successor map.

## Refresh an existing RFEM target safely

Before a dependent native write, compare the last committed values on each side with the current building and live RFEM. Confirm the same pair, component, field meaning, parent, interval, mapping and units. Use the stored transformation and field tolerance. Different physical and analytical reference positions can be intentional.

- When only the building changed, send its authorized mapped change to Structural Modeling. When only RFEM changed, preserve its current value and report a pending structural-side difference.
- When neither changed or the normalized targets already agree, verify and reuse. When both changed to incompatible values, hold the affected group and return both current values with their baselines.
- For a missing or stale baseline on an existing target, recover saved evidence if possible. Report current differences only until the user resolves the conflicting intent or explicitly authorizes a replacement baseline. Preserve analysis-only edits. Do not treat an existing model as empty.
- For a genuinely new pair with an authorized initial target, start from the actual verified input and native readback. Only mutually reconciled fields and independent approved groups can advance. Keep the previous committed data for unresolved or unpaired records. Preserve the physical and analytical values separately when deliberately different.

## Scope of a commit

Preview a conflicted batch by default. A separately authorized group may advance only if its dependencies are independent and both sides can persist and read a verified group receipt. Keep the last whole-pair marker until all scopes agree. For the next comparison prefer the committed group values and revisions for covered fields. Uncommitted groups inherit the earlier common values. If scoped history cannot be retained, do not partially publish.
