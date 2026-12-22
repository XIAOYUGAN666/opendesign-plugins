# How to choose a method

Match the method to the decision the user needs. A list of candidate algorithms is useful for orientation. It does not define what is allowed or installed.

| Evidence | Engineering judgment | Methods worth considering |
|---|---|---|
| Known alternatives or a small catalog | Can all legal assignments actually be checked? Distinguish subsets of sizes from assignments to members | Direct comparison, enumeration or a grid |
| Many repeated members | Group by role, span, restraint, load pattern, fabrication and shared controls. Check asymmetric loading and outliers | Grouped sizing, local search, mixed-integer methods |
| Shape or stiffness varies continuously | Check smoothness, meaningful resolution, sensitivity and interactions. Quantity sensitivity alone says nothing about structural response | Constrained continuous optimization, pattern search, particle swarm (PSO), differential evolution (DE) or CMA-ES |
| Locations, counts or connections change | Identify admissible configurations. Rebuild connectivity, action distribution and correspondence | Constructible templates, genetic algorithms (GA), ant colony or a project-specific method |
| Each evaluation is expensive | Compare the available evaluations with the information needed to distinguish options. Verify near limits with real solves | Sampling, Bayesian optimization or surrogate assistance |
| Several goals compete | Distinguish a mandatory cap from a preference. Determine whether a single recommendation or a set of tradeoffs is needed | Priority ordering, constrained single-objective search, Pareto comparison or NSGA-II |

Prefer direct evidence when available. Account for domain size, resolution, coupled behavior, the cost of refreshing dependent analyses and the user's definition of success. Use methods outside the table where justified. If progress stalls, consider changing the grouping, search space within the brief, method or level of approximation. Keep the same hard requirements, prior evidence and remaining budget. Do not change the engineering comparison to manufacture a gain.

**What would change the choice?** A reliable smooth response may justify a gradient-based method. If rounding or changes of the governing case create jumps, consider discrete or derivative-free methods. Population methods need enough distinct evaluations to learn from feedback. When only a few solves are affordable, testing different engineering hypotheses directly may be more informative. A surrogate needs relevant observations and an independent check of its predictions. Never count predicted alternatives as RFEM evaluations.

**Tradeoff example.** Two roof schemes pass the same checks. One is lighter and the other has less displacement. When displacement is a hard limit, exclude violations first. When both criteria matter independently, show the gains and losses. Ask for a preference only if one choice must be made and existing priorities cannot settle it.

For a search, record the selected method and reason, the actual execution environment, relevant settings needed to reproduce the result, coverage and why the work stopped. This belongs in the existing decision record. An unexecuted method remains a proposal.
