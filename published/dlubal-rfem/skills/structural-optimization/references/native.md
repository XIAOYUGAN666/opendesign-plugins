# RFEM native route

Check installed version, actual license and enabled add-ons, editable parameter bindings, target criterion, start mechanism, execution status, selected state and accessible results. A setting class, dialog or enum alone is insufficient. Use inspect_rfem_api for installed signatures. If the round trip cannot be demonstrated, consider [external search](search.md) only when the brief permits substitution and no native operation remains pending.

1. For GlobalParameter inspect symbol, unit, definition type, formula, min/max, increment and steps. Eliminate cycles. Perturb and restore an independent driver on the trial model to prove downstream changes.
2. For OptimizationSettings inspect active parameters, target_value_type, target_global_parameter where applicable, optimizer_type, sensitivity and fraction of variants. Consider total weight, displacement, member/node/surface deformation, cost, emissions or an eligible formula. Validate quantity factors and any constraints outside the objective.
3. Use all mutations only within budget. Random mutations, particle swarm and ant colony are search choices, not proofs of optimality. Reserve full verification. Record aborted and unreported variants separately from eligible results.
4. Read the selected model and assignments, then check external constraints. A design add-on may screen alternative sections with existing forces. Apply the selected section to the actual trial structure, refresh dependencies and solve the changed model before acceptance.

## Map the choice to RFEM

Read `OptimizationSettings.optimizer_type` in the installed API. Interpret the available states of active independent parameters after formulas and units are resolved.

| OptimizerType value | When to consider it | What to verify |
|---|---|---|
| `OPTIMIZER_TYPE_ALL_MUTATIONS` | The full finite domain fits | Active states match the requested options. Reconcile exclusions and aborted variants |
| `OPTIMIZER_TYPE_RANDOM_MUTATIONS` | Explore a broad domain with limited runs | Record the planned fraction and the actual evaluated assignments. Coverage may be uneven |
| `OPTIMIZER_TYPE_PARTICLE_SWARM` | Coupled parameters with meaningful nearby states | Budget multiple updates. Inspect whether different positions map to distinct designs |
| `OPTIMIZER_TYPE_ANT_COLONY` | Encoded combinations of repeated choices | Confirm legal transitions and final assignments. A ranking does not prove exhaustive coverage |

These are method-selection heuristics. Verify that the native target matches the requested quantity. Total weight, net material volume and number of purchased sizes are different objectives. If a hard rule can only be checked after a run, retain enough alternatives to filter and verify it. If the interface exposes only one winner that violates the rule, report the gap or change route within budget. Do not call that evidence that the whole domain is infeasible.

## Prove the round trip

Separate parameter inspection, a reversible perturbation, optimization launch, monitoring, stopping, result retrieval and application. Check each capability for the installed environment before launching. A general calculation command is not proof that an optimization started. A setting with zero active variants cannot conduct a search. If only ordinary solves are available, consider a reproducible external strategy under the same authority. Do not switch while the previous job may still be active.

For small discrete spaces compare all variants with the available budget. For random, swarm or ant methods estimate the number of runs from active states and the configured fraction, including sensitivity work. Limit cost by actual executions, not visible result rows. A single launch can evaluate many variants. When the upper cost cannot be bounded, do not launch against a hard spending cap.

Distinguish model optimization from section screening inside a design add-on. A screening result using prior forces or deflections is a proposal. Recheck the modified system. Native result tables can omit aborted variants. Report attempted counts as unknown when the software does not expose them. Verify which state is active after selection and export the actual trial vector for independent review.
