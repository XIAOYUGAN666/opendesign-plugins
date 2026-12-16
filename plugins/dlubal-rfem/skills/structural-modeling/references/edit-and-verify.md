# Edit and Verify

Bind the intended RFEM model with its current native handle. For a new target verify the empty model's global orientation before creating geometry. For an existing target confirm the observed frame and dependent objects. A section or material may be shared. Read every assigned object before changing it. Limit a one-member edit to that member and its approved dependents. Compare old and intended absolute values in the same units and frame.

Prefer the admitted typed operations where they represent the request. Check object fields with inspect_rfem_api. If the typed operations cannot represent a change, report the precise missing capability. After a timeout or ambiguous result, query the original execution using get_rfem_execution, then read the actual objects before submitting the missing part of a batch.

Read back actual fields based on the change. For geometry, check node and axis coordinates, A-to-B order, section orientation and offsets. For boundaries and topology, check dependent object references and each applicable release and support degree of freedom. For a saved deliverable, verify the intended native target and persisted fields. Check the opening view independently from the model coordinates.

Return native identity, units, old and new values, relevant affected and held fields, native object references, evidence for adopted assumptions, save status and verification limits.

### Read and update the same model

Use read_rfem_objects with the verified model_guid and up to 100 refs (kind, no and required parent fields). Retain digests and compare physical quantities, directions and assignments. For a missing target choose create only when authorized. To replace one existing object use edit_rfem_objects with action update, expected_digest and its complete fields excluding no. Include the parent load case for child objects. Keep a unique execution_id and reconcile it before retrying. Refresh actual state after partial writes and check all shared definitions and held values. Never recreate the model to append another batch.

### Persistence

The analyst uses save_rfem_model with model_guid, /workspace/ target, explicit create, update or save_as, include_results and execution_id. A successful save is not proof of retained results. Use open_rfem_model only for a closed authorized project file. Rebind the returned identity, read representative objects and verify the requested results. Never close unsaved work or redirect an in-place request. Keep the working model unchanged throughout comparisons.
