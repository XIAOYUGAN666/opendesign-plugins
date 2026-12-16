# Implement a search and use RFEM feedback

Choose the simplest implementation that answers the brief credibly. Small comparisons can use direct reasoning. For larger searches, design the procedure, choose a suitable library or write a project-specific program. You may combine this with [native optimization](native.md) if actual controls, cost and results are accessible. No preset sequence of algorithms is required.

## Where the work can run

- Check the current executor's tools, runtime, dependencies and permissions. Use typed object operations on the authorized target. The managed connector does not expose arbitrary scripts. Do not assume package imports, project files or a general shell are available there.
- If a separate program is useful, the coordinator with authorized project tools can implement and run the numerical work. Exchange the problem and data. The coordinator reviews the request and chooses how to implement it. Never relay unreviewed commands or use another tool to bypass a denial. A single agent with both capabilities can perform these steps in sequence.
- Check a known case or a boundary value to catch mistakes in dimensions, units, direction and assignment. Keep enough information to reproduce the candidate generation, including actual dependencies and random seed when relevant. If the required environment is unavailable, consider another permitted method within the brief. Explain any remaining limitation.

## What crosses the boundary

| Exchange | Keep it sufficient to decide |
|---|---|
| Engineering problem to generator | Baseline revision, independent variables and stable group keys, allowed values and units, coupling and protected objects, objectives and constraints, remaining allowance and prior outcomes |
| Proposals to trial owner | Candidate key, baseline revision, complete absolute assignments for the scoped variables, units and expected benefit. Flag any estimates. Check for conflicting shared assignments and exceptions |
| RFEM feedback to generator | Actual assignment and revision, evaluation status and reference, controlling object and case, measured performance, adverse changes, coverage gaps, remaining allowance |

Use compact batches accessible to both parties. The program proposes alternatives. Keep model changes, calculation and result retrieval with the authorized RFEM tools and one trial owner. A ranking, a predicted response or a successful program exit cannot establish structural adequacy.

## Let the result guide the next decision

Read back the actual changes before solving. Rebuild load distribution, connectivity, dependencies and building correspondence when affected. Follow [evaluation and recovery](evaluation.md). An independent clearance violation can exclude an option. A failed stability check may depend on interacting members. Inspect the controlling mechanism before rejecting a whole group. Missing evidence remains unresolved. A pending execution still consumes budget.

If moving a support reduces drift but blocks a protected opening, reject that arrangement even when it ranks first. If a different layout changes how loads reach the supports, refresh those actions before comparing reactions. If a weight saving increases deflection, apply any mandatory limits first and show the tradeoff among eligible options. Change the method or stop when new evidence warrants it. Keep the original for comparison and submit only verified recommendations for [review](decision.md).
