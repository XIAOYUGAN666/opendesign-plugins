# Parameter binding and change propagation

Start with the intent, stable record and what must stay fixed. A name on a panel, a catalog key or an enabled slider is only a lead. Read the actual input, output and their connection in the current definition. Resolve the real controls before any write.

## Locate the effective driver

1. Confirm the definition and revision. Find the relevant system sheet from the entry, then match function, category, leaf and actual record. Intersect the requested scope with the active filters. A project, site, building, storey, space, zone, orientation, phase, assembly, family, explicit selection and single record are independent filters. Report matched and excluded counts. Protect the original selection from accidental expansion.
2. Join common, category and leaf candidates with [Fields](catalog/fields.md). Remove inapplicable fields. Resolve the source of the effective value and any consumer outside the selection. For each relevant key capture its type, unit, interpretation, value origin, default, supported range and step, write location, component instance, port or expression, solver rule, held feature, consumer records, output pieces and measurement. A user-interface range alone is no engineering constraint.
3. Trace actual inheritance and overrides. Record project or grid values, system or family defaults, shared variables and instance exceptions separately. Honor the existing definition's precedence. For new controls declare an unambiguous hierarchy, normally instance overrides over an applicable family value over its explicit default. Read-only facts, fixed constraints and formula outputs cannot be overridden as free inputs. Change the upstream input or establish a new valid rule.
4. Build a dependency set for shared variables, attached geometry, host faces, openings, cuts, joins, arrays, interfaces, equipment ports and held neighbors. A link enables lookup. Movement needs a defined attachment or formula. Trace indirect expression references as well as visible wires. Detect cycles, inconsistent requirements and changes beyond authorization before writing.
5. For one item sharing a driver, create a local override or split the binding when allowed. Keep the other consumers stable. For batch edits preserve deliberate exceptions unless included by the user. If changing the shared input is intended, include all its consumers and report the full effect. Never apply conflicting targets to one slot or silently broaden a one-item edit.
6. Read and merge the relevant existing data. Preserve unrelated panel lines, comments, rule keys and existing controls. After an authorized edit, solve and inspect actual geometric changes, unchanged exceptions, counts, interfaces, saved values and new diagnostics. If a value changed without the intended output, trace override, wire, stale solution, missing branch, held constraints and wrong document before trying another write.

## Profile 3.0 control conventions

Use this section only after confirming the matching control layout. Equivalent project definitions can have other locators.

- `scope` uses `path | RecordID | level | zone`. A star is unrestricted. `scope.follow` changes the search set between matches, downstream or connected records. An expanded search can also expand batch candidates. The selected type/subtype further restricts that row. Never confuse the first matching value with the whole selection.
- Read `project.guidance`. `project.inspect` and `project.intent` identify the record and key to examine. They are query controls. Writing a control or solving still requires the appropriate scope even if the intended result is diagnostic. Use existing readback for an inspection-only request. Read `project.evidence` for values, restrictions, hosts, rule and dependency clues. Review the full relation graph when necessary.
- A panel can select the current key implicitly. Prefer an explicit `width=...` or `RecordID.width=...` with an actual typed value. Single-record entries take precedence over group entries for the same key. Reject duplicate assignments. An empty entry or `-` clears pending input only. Preserve other active edits. A bare number may change meaning after a dropdown change.
- In this profile the project's method panel wins as a whole for the same record over bundled methods. An active category edit can override the method value. Merge the selected method, then reread the effective value. Inspect `project.actions`, `project.notes`, `project.issues` and each affected discipline's warnings. A suggested action is not a solved result.

### A binding trace for a compatible wall and window

In the reference wall form, the sixth dimension (index 5) controls opening width. In the frame form the first dimension (index 0) controls width. The two may use the same named variable. Trace both actual expressions and reverse references, including another panel that reads the effective window width. Reuse the variable only for consumers meant to change. When isolating the window, split or redirect the matching aperture driver too. Preserve the fixed jamb and independent exceptions. Check the opening cut and installed frame separately, including any designed fitting clearance. Do not assume the two widths are equal when clearance is part of the rule. These slot positions belong to the specified forms only.

## Resolve change types by their effects

| Request | Evidence and effects |
| --- | --- |
| Change finish, material, grade or performance | Identify metadata, appearance, shared material, physical composition and analytical property separately. Touch only the requested domain |
| Change position, direction, length, curvature or section | Establish world and local frames, anchors, end references and stations. Preserve direction, roll, eccentricities, cuts and mandated clearances. Rebuild attached features that actually depend on the change |
| Reconfigure levels, walls or openings | Reconcile host surfaces, joints, room boundaries, finishes and interfaces. One opening can drive several objects. Determine which edge or center is held |
| Change spacing, count, route, assembly or topology | Resolve fixed boundaries, maximum or fixed pitch, count, end allowance, exclusions, ports and continuity. Derive only when a controlling constraint is known. Emit kept, new, moved, split, merged and retired IDs before publishing |
| No suitable driver | Retain the real object and choose the smallest sufficient [project generator](project-generators.md). Surface only the unresolved design decision or missing capability |

A change of window width can hold the left edge, right edge or center and may share a variable with its wall opening and shading. If one storey is requested, enumerate all consumers first. Drive the shared aperture only if every affected instance is intended. Otherwise isolate that storey or unit, preserve exceptions and measure both the opening and the frame.
