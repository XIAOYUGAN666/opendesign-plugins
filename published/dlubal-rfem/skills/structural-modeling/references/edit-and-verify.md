# Edit and Verify

Bind the intended RFEM model with its current native handle. For a new target verify the empty model's global orientation before creating geometry. For an existing target confirm the observed frame and dependent objects. A section or material may be shared. Read every assigned object before changing it. Limit a one-member edit to that member and its approved dependents. Compare old and intended absolute values in the same units and frame.

Use typed operations or an authorized Python SDK program. Inspect fields, enums and signatures with `inspect_rfem_api`. Follow its offset for more entries. Check every operation against the live installation, delegated scope and required license.

Read back actual fields based on the change. For geometry, check node and axis coordinates, A-to-B order, section orientation and offsets. For boundaries and topology, check dependent object references and each applicable release and support degree of freedom. For a saved deliverable, verify the intended native target and persisted fields. Check the opening view independently from the model coordinates.

Return native identity, units, old and new values, relevant affected and held fields, native object references, evidence for adopted assumptions, save status and verification limits.

### Read and update the same model

Use read_rfem_objects with the verified model_guid and up to 100 refs (kind, no and required parent fields). Retain digests and compare physical quantities, directions and assignments. For a missing target choose create only when authorized. To replace one existing object use edit_rfem_objects with action update, expected_digest and its complete fields excluding no. Include the parent load case for child objects. Keep a unique execution_id and reconcile it before retrying. Refresh actual state after partial writes and check all shared definitions and held values. Never recreate the model to append another batch.

### Python SDK programs

Use `run_rfem_script` for batches, unfamiliar object families or a task-specific algorithm. It runs inside connector Python with `app`, `rfem`, `common`, `math` and limited builtins. Imports, file builtins, private attributes and session-wide closure are disabled. The application can have wider privileges than the project. This is a potential write even for a probe. Respect the script permission and preserve protected originals. A request for hard isolation requires an isolated application environment.

Pass the authorized `model_guid`, code and one unique UUID as `execution_id`. Keep the same scoped `context_id` for follow-up work if needed. To discover open identities without selecting a target, print only the GUIDs from `app.get_model_list().model_info`. Never guess from the active window. Create a new model only when authorized, in a fresh context. Read the new GUID. Verify the actual axis and call `refresh_orientation()` after creating a model or changing its axes.

For example, on an already confirmed target, inspect the SDK signatures and sample identifiers before choosing a batch.

```python
print(app.get_active_model().guid)
ids = app.get_object_id_list().object_id
print(len(ids), [(item.object_type, item.no, item.parent_no) for item in ids[:5]])
```

Print compact summaries and stable keys. Page large reads by ranges and compare unique keys with expected coverage. Save the program digest, target and version with each receipt. For `running` query `get_rfem_execution` with the exact UUID. For `busy` check the active UUID. On `unknown` retain the target and inspect the native session. Avoid resubmission. Validation errors identify the caller line where available. After a failed write read actual changes first, then correct only the missing portion under a new operation ID. A script can leave partial changes.

### Persistence

The authorized owner uses save_rfem_model with model_guid, /workspace/ target, explicit create, update or save_as, include_results and execution_id. The optimizer may persist only a separately authorized trial. A successful save is not proof of retained results. Use open_rfem_model only for a closed authorized project file. Rebind the returned identity, read representative objects and verify the requested results. Never close unsaved work or redirect an in-place request. Keep the working model unchanged throughout comparisons.
