# Read back only what the request requires

State what evidence belongs to each deliverable. A successful operation, a picture, a solved definition and a reopened file establish different facts. Do not mutate a document in a check-only task simply to obtain stronger evidence.

| Requested outcome | Inspect and report |
| --- | --- |
| Explain or diagnose | Bound target, available evidence, exact symptom, competing causes, first unsupported conclusion and next useful observation |
| Standardize Rhino | Reconcile source occurrence IDs to retained, split, merged, excluded and protected IDs. Inspect hidden objects, transforms, valid geometry, names, four-level leaf paths, user text, count flags, references and duplicates. Preserve intended open shapes |
| Create or edit a definition | Read actual input, effective value, exceptions, warnings, geometry, held faces or stations, connected outputs and protected neighbors. For editable delivery confirm the saved rule and dependencies can reproduce the requested scope |
| Preview | Identify the displayed solution and any original objects under it. Use the appropriate view for appearance. Measure dimensions on native geometry or computed geometry in the correct frame |
| Publish | Follow [one publication route](rhino-publication.md). Verify intended and actual piece sets, native objects, layers, ownership, measurements and unmodified scope |
| Deliver or exchange files | Check each requested save and when in scope reopen from storage, rebind, solve if authorized, and compare the stored identities, values, connections and resulting geometry. A save response alone is not proof of reopening |

Use relevant local frames and tolerances for points, sections, curves, surfaces, orientations, clearances and interfaces. A checksum or bounding box helps locate differences. Read actual geometry to resolve them. Inspect non-structural outputs too. If a capability has no measured evidence, describe it as unconfirmed, including the exact missing dependency.

For first save into a bound project, the coordinator resolves authorized, non-conflicting names from the current project view or user-specified target. Use the current native save and open tools with verified `/workspace/<name>.gh` and `/workspace/<name>.3dm` file locators where supported. Always specify a /workspace/ target and create, update or save_as. Verify the active identity before update. Do not guess a local path or use a new file against an in-place request. Protect outstanding edits before opening or replacing any document.

Separate each working revision, successful write, save, reopen and reproducible result. For transfer of a paired building check the live and persisted pairing, current GH solution and matching Rhino geometry, plus physical axes, surfaces, stations and junctions as applicable. If an interruption or user edit changes the solution, inspect the real state of the affected range. Reconcile first, then resume only what is missing.

After classification, run the [independent comparison](classification-workflow.md) on the saved revision. Check source integrity, unsaved changes, inherited display attributes, hidden or locked scope, nested occurrences and protected peers. Reopening an already loaded Rhino document can yield `opened_from_disk=false`. Record that as activation. For GH, reopen the definition and solve in a fresh session within authorization. Verify persisted rules without temporary script variables.

Use only declared file actions admitted for this project. Confirm the target again after each save or switch. Activating an already open document is not evidence of reading the file from disk. If a file action is unavailable, report the pending step. Do not try another interface, a raw path or a script to bypass admission.
