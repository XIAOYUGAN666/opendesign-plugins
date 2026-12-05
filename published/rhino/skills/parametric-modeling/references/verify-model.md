# Verify Model

Check unique component and piece IDs, geometry validity, register coverage, target layer assignment, axis ownership and continuity, attachment consistency, and connected load paths where required. Preserve intentional open ends. Test non-structural parts as well as primary members.

Select one independent dimensional edit and one edit with declared dependents. Record the effective input, measured piece identities, coordinates, dimensions, orientation, and affected and unchanged outputs. Check a curved path or rotated cross-section when applicable. Compare points, curves and measured extents in the correct frame; a geometry checksum is supplementary evidence.

Re-solve before publishing. Confirm target Rhino and Grasshopper document IDs, current output ports and piece IDs. Use the admitted GH output application route with explicit target binding, or an admitted project script that preserves the same update semantics. After publishing, verify actual Rhino objects, layer and identity. Save and reopen the native definition and Rhino document and verify that the solution and identifiers can be reproduced. For retries, read the actual saved and open states, resume the incomplete stage, and avoid duplicate pieces.
