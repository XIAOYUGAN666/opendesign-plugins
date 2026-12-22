# Decide from current evidence

With permission use calculate_rfem_model for the bound GUID. On a running, unknown or interrupted execution use get_rfem_execution with the original ID. Reconcile application state before any repeat. A successful calculation is evidence of solving only. Query the admitted result kinds, units, loadings and limits. Partition by object and loading. A capped or ranked list cannot establish coverage. Require expected, examined, excluded, missing and affected IDs. Deduplicate by object, situation, check and location.

| Gate | Evidence required |
|---|---|
| Model | Intended load paths, connectivity, end releases, eccentricities, restraints and interface reactions |
| Conditions | Applicable basis, material compatibility, exposed assumptions and allowed changes |
| Actions | Required scenarios, exclusions, combinations, load balance and mass source |
| Calculation | Same revision, successful required analyses, diagnostics, response direction, equilibrium and relevant modal participation |
| Strength | Each material and applicable failure mode, controlling object, situation, case, station and demand versus resistance |
| Stability | Both system and members, effective lengths, bracing, second order and imperfections as applicable |
| Service | Relative response against the correct reference, direction and duration, plus triggered drift or vibration limits |

Record pass, conditional pass, fail, undetermined or justified not applicable per gate. A missing check is not zero. For demand/capacity criteria use the defined upper limit. A buckling multiplier alone does not verify member stability. Resolve every adverse or missing critical mode. A permitted independent method must cover the actual shape, axes, material, boundary and result set. Report its version and limitations separately. Preserve native warnings. Return undetermined if a critical mode remains unsupported. One proven failure is sufficient to report failure even if other checks remain missing.

For timber check shear and torsion together where applicable, effective restraint and curved-member behavior. For biaxial steel compression examine span and end effects. For panels, composites, cables and contact use relevant local modes, cracking, tension, initial conditions and mesh dependence. Do not extrapolate a rectangular, linear or simple-span formula to other mechanisms.

## Read bounded results

Use `read_rfem_results` for the kinds actually offered. A page of rows, even one marked complete for that query, can represent only part of the requested scope. Compare distinct required checks with observed, excluded and missing items. Continue only within the same revision, result state, filters and loading scope, using the declared continuation or non-overlapping requests. Discard stale pages after a change. If coverage is still uncertain report the gap, blocked decision and next available action. Do not recalculate merely to fill a read gap.

Use the installed `read_rfem_results` schema. Partition requests at its object, loading and row limits. Copy each `next_cursor` into `cursor` on the otherwise identical request. On `stale_cursor` discard prior pages and check the input revision. Inspect coverage and original warnings. Check timber_member_design_ratios, nodal_support_reactions, modal_mass_participation and calculation_diagnostics when relevant. A missing quantity, mode, unit or criterion blocks that check even when all requested object IDs occur.

Separate absent results, unsupported SDK methods, missing module licenses, denied access, pending solves and failed calculations. If a typed result is unavailable, inspect the matching SDK and consider an authorized `run_rfem_script` query. This still requires script permission. Do not use it to evade a denial. Record the source revision, method, units, object range, loadings and any missing rows. A completed script alone provides no evidence that a design check passed.

Query calculation_diagnostics for one LC at a time, even after a failed solve. RFEM 6.16 exposes the diagnostic code via get_result_table. Treat absent or unreadable codes as unverified. For support reactions compare the full six components and their signed equilibrium in a common frame. Read the returned model_guid after every save_as. A changed GUID alone does not establish an independent trial.
