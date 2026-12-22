---
name: structural-optimization
description: Use when someone wants to explore what could improve in a structure, compare alternatives, reduce material, cost, carbon or fabrication variety, improve performance, or reconsider geometry, connections or layout under competing requirements.
metadata:
  display-name: Structural Optimization
---

# Structural optimization with RFEM

Use engineering evidence to decide what is worth changing. Choose, adapt or combine methods for the actual building. You may design and implement a new search with the available authorized tools. The choice of library, data structures, parameter tuning and search mechanics belongs to the executor. Preserve the brief and the credibility of the comparison.

## Start with the decision

| User intent | Start here | Stop here |
|---|---|---|
| Can this be improved? | Inspect quantities, repeated families, governing responses and uncertainty | Ranked opportunities and risks, without writing or solving |
| Make it meet requirements | Use structural-analysis to diagnose and correct | Verified adequacy or the specific unresolved requirement |
| Compare named options | Align scope, assumptions and quantities | Verified comparison, working files untouched |
| Seek improvement | Define the [problem](references/problem.md) and a defensible search | A reviewed choice, or a reason improvement was not established |
| Adopt or synchronize | Confirm the selected state and authority | Verified working revision and any requested building return |

Infer technical details from the model. Ask only if unresolved priorities, permission or resources change the decision. Do not ask the user to choose an algorithm by default. Respect an explicitly required method. If unavailable, explain the limitation and seek agreement before substituting it.

## Choose the method from the engineering problem

- **Few valid discrete options:** compare directly or enumerate if coverage is affordable.
- **Repeated sizes or coupled families:** consider grouping, neighborhood search or a custom assignment strategy. Preserve exceptions and shared drivers.
- **Geometry, materials, layout or topology:** consider continuous, discrete or mixed methods according to what the model can regenerate and verify. Check clearance, connectivity, load paths and changed identities.
- **Expensive analysis or competing objectives:** consider sampling, surrogates or multi-objective search. Keep predictions distinct from verified outcomes.

These are examples. Choose the [method](references/selection.md) that best fits the objective, variable domain, constraints, response behavior and available evaluations. Use [native optimization](references/native.md) when it can express and return the required result. Otherwise consider [external search](references/search.md) with RFEM as evaluator. Use a combination where it adds value. Explain the choice briefly and adapt it when evidence changes.

**Who runs it?** Verify native controls and readback before choosing RFEM optimization. The optimizer can implement a custom strategy using delegated project files and execution. Use the matched SDK through `run_rfem_script` or typed operations on the authorized trial for actual structural evaluation. If a capability is missing, share the scoped problem and available evidence with the coordinator. Respect denials. Keep the working model, design basis, structural system, budget and publication scope within the user's authority.

## Execute and judge

1. Verify the RFEM revision, analysis basis and adequacy verdict. Preserve the original even if a new requirement disqualifies it. Resolve missing structural evidence through structural-analysis before a full search. Standalone structural studies need no building pair. For a required return, establish reproducible outputs and protected geometry with the building owner first.
2. Define success, hard limits, permitted changes, budget and review reserve. Confirm an isolated trial reflecting the current state, including relevant unsaved edits. Distinguish proposal generation from authorized RFEM operations. Use only the tools actually available to the current executor.
3. Use RFEM to obtain comparable structural evidence. Read actual assignments, refresh affected dependencies and check coverage, governing cases and adverse effects. Apply [evaluation and recovery](references/evaluation.md) when a proposal fails, evidence is incomplete or an operation is pending. Use the governing mechanism to decide what to try next.
4. Stop at the agreed goal, exhausted scope or budget, stagnation or lack of defensible further action. Report what was actually run, what improved, tradeoffs and remaining limits. Follow [decision and handoff](references/decision.md). The optimizer releases the trial. The analyst verifies and applies only authorized changes to the working model. A single executor can take these responsibilities in sequence.

**Example.** The brief asks for fewer roof sections with a fixed roof line. A lower-volume proposal fails a stability check. Inspect which changes can affect the controlling member's forces, section or restraint. Changing another bay may help only if the responses interact. Recheck affected reactions, section count and the held reference. If every feasible alternative requires a prohibited change, retain the original and explain the unresolved goal. Limit conclusions to verified evidence.
