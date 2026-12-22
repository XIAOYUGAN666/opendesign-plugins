# Turn intent into a bounded problem

Write one task card with baseline identity, conditional assumptions, target direction and unit, hard limits, preferences, permitted variables, protected fields, method, cost budget, stopping rule and delivery scope. Ask about tradeoffs only if they change the assignment. Preserve use, architectural intent and analysis basis by default.

- Quantity may mean analytical volume, measured physical volume, mass or procurement. Choose and reconcile one basis per comparison. Treat fabrication families, cuts and identical sections separately. Use supported cost and emissions factors with declared boundaries or report a proxy.
- For performance name direction, situation, service duration, response and comparison limit. Higher frequency is not universally better. Compare the same disturbances for robustness. Do not invent probabilities.
- Each variable needs a stable target, authorized writable source, initial value, unit, range or set, resolution, held reference, dependencies and readback. Separate absolute values from deltas.
- Changes to sections, reinforcement or materials affect mass, stability, eccentricities, interfaces and method eligibility. Surface or shell changes affect meshing, openings and normals. Cables and membranes may require form finding, prestress and construction stages. Changes to support layout, geometry, count or topology require renewed load paths, action distribution and identity lineage. Use realizable connection options.
- Reject improvements based on omitted checks, softened loads, changed acceptance limits or artificial fixity. Changing a research premise creates a separate scenario.

## Diagnose the opportunity before selecting variables

| Signal from the model | Candidate intervention | Evidence that might reverse it |
|---|---|---|
| Large quantity and low demand across comparable situations | Resize or change grades in compatible families | Serviceability, minimum dimensions, fire or connection requirements |
| Many near-identical sizes, short production runs | Consolidate by actual used section and fabrication family | A heavier standard size, stock lengths, tolerances or changed bearing details |
| Repeated drift, vibration or local deformation pattern | Change stiffness distribution or spacing where permitted | Reversal, diaphragm participation, added mass, unusable clearance |
| Concentrated demand or highly uneven reactions | Inspect load paths and boundary modeling first | A modeling error calls for diagnosis, not optimization |
| Large sensitivity to uncertain support or material behavior | Compare performance across declared scenarios | No defensible bounds or no common performance measure |

Distinguish **engineering feasibility**, **eligibility for this brief** and **improvement**. Example: six sizes may pass analysis but exceed a new limit of four. Report the original as a reference outside the target domain. If the cap is mandatory, a compliant heavier design may be the preferred feasible choice but cannot be described as a material saving. If reduction is also mandatory and none qualifies, report no qualifying proposal found within scope.

For an unfamiliar variable ask what changes physically, which relationships become stale, what action regenerates them and which independent observation tests the result. If a required output has no reproducible route, request an authorized local rule or hold that variable. Do not assume that an RFEM parameter is also a GH input.

**A compact brief** can read: minimize installed volume in m³ over the same measured scope, then fewer sizes within the stated measurement tolerance. Hold supports, use and finished levels. Change only library sections in named groups. Compare at identical analysis conditions. Report assessed alternatives without adoption. Fill budgets from actual limits. Do not infer a hard cap from a preference.

## Identify the return obligation

Distinguish a structural driver from a required building output. An analysis-only initial stress can remain in RFEM. A specified installation tension needs an agreed persistent construction field if it is a deliverable. A form-found surface is a geometry output and needs a reproducible geometry binding and tolerance check. An indirect mapping is valid when the required output can be regenerated and measured. A missing slider for a solver-only variable need not block that route.

“Keep geometry” may protect the envelope, reference levels or every finished face. Resolve it from the brief and measured constraints. With a fixed top face a depth change may move the underside and shift analytical eccentricity. If every face is fixed, exclude changes that move any face. Ask only if the alternatives change the permitted search.
