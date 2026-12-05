# Verify Model

Check unique component and piece IDs, geometry validity, register coverage, target layer assignment, axis ownership and continuity, attachment consistency, and connected load paths where required. Preserve intentional open ends. Test non-structural parts as well as primary members.

Select one independent dimensional edit and one edit with declared dependents. Record the effective input, measured piece identities, coordinates, dimensions, orientation, and affected and unchanged outputs. Check a curved path or rotated cross-section when applicable. Compare points, curves and measured extents in the correct frame; a geometry checksum is supplementary evidence.

Re-solve before publishing. Confirm target Rhino and Grasshopper document IDs, current output ports and piece IDs. Use the admitted GH output application route with explicit target binding, or an admitted project script that preserves the same update semantics. After publishing, verify actual Rhino objects, layer and identity. Save and reopen the native definition and Rhino document and verify that the solution and identifiers can be reproduced. For retries, read the actual saved and open states, resume the incomplete stage, and avoid duplicate pieces.

For a first save to a bound project, inspect `/workspace` and choose unused matching file names. Pass `/workspace/<name>.gh` and `/workspace/<name>.3dm` as `file_path` to the existing save tools. The native project binding resolves these names. Reuse the same project-relative names for open and readback. Use the returned file name and document ID as the receipt. An existing model can be saved in place by omitting `file_path` once its identity and destination have been verified.
