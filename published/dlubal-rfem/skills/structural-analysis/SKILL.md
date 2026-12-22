---
name: structural-analysis
description: Use when a structural model needs loading, calculation, diagnosis, a judgement of adequacy, or limited changes to meet requirements. Includes questions about warnings, excessive movement, instability or missing checks.
metadata:
  display-name: Structural Analysis
---

# Structural analysis and necessary corrections

Identify the requested endpoint. Explaining a symbol or reading results is read-only. A request to calculate does not authorize redesign. Use an existing RFEM model directly when available. For missing structural objects use structural-modeling. For a paired transfer use building-exchange. Read the installed entry for each transition.

| Task | First action | Reference |
|---|---|---|
| Explain a warning or investigate a failed solution | Bind the exact revision, read the first diagnostic and affected objects | [Diagnosis](references/diagnosis.md) |
| Decide what to consider | Determine intended use, scope, design basis, assumptions and decision criteria | [Basis](references/basis.md) |
| Prepare actions and combinations | Map physical sources and directions to actual receivers | [Actions](references/actions.md) |
| Solve or interpret | Check coverage, units, controlling cases and missing results | [Judgement](references/judgement.md) |
| Make the smallest authorized correction | Identify cause, dependent results and stop rule | [Diagnosis](references/diagnosis.md) |
| Deliver or hand off | Separate model, calculations, decision and physical deltas | [Delivery](references/delivery.md) |

For an end-to-end request follow basis → diagnosis → actions → judgement → bounded correction → delivery. Use one model writer. Keep the execution ID and read back before retrying. Never certify a building from a completed solver run. Stop when the requested question is answered. Transfer an eligible result to structural-optimization only for a requested search. Transfer physical deltas to building-exchange only within the authorized scope.

## Reach a defensible decision

Treat the question, calculation scope and permission to change the design as separate inputs. For a full study:

1. Bind the exact revision. Trace supports and load paths. Identify what governs by use, exposure, materials and system. Freeze the applicable basis and list exclusions with reasons. For research label scenario values and what could invalidate them. Resolve only decisions that alter the brief, feasibility or necessary authority with the user.
2. Build action cases from distinct sources, reconcile self-weight, tributary areas, signs and mass, then derive required combinations. Check directional, stability, dynamic and local effects when triggered. A previous project's list is only a prompt to investigate.
3. Use admitted operations on the verified GUID. Capture the execution ID. If the reply is uncertain, query `get_rfem_execution` before any repeat. Compare intended and executed cases, balance and deformation shape before interpreting ratios. A changed dependency invalidates its old evidence.
4. Judge model, conditions, actions, calculation reliability, resistance, stability and serviceability separately. Reconcile expected objects and checks to actual evidence. Each gate returns status, controlling object and case, basis and remaining gaps. One demonstrated failure establishes failure. Otherwise a critical gap prevents a pass. A conditional pass requires complete applicable evidence under stated conditions.
5. If corrections are requested, distinguish a bad model, inappropriate check and genuine excess demand. Try the smallest justified change with a predicted effect. Review changed dependencies and all affected checks. Stop on adequacy, loss of authority, exhausted budget or no evidence for a different action.

**Example.** A steel frame with timber infill solves and one steel member exceeds its limit. No timber row appears among the first results. Report the proven failure and the unresolved timber coverage separately. Determine whether the infill participates, check module scope and pagination, and seek an applicable method if required. Repeating the solve or enlarging an unrelated member cannot supply a missing check.

## Reviewing an optimization recommendation

Take control after the trial writer releases it. Check actual assignments and identical evaluation conditions. Review the controlling tradeoff, new warnings and evidence for protected objects. For comparison return the finding on the trial. For adoption require explicit scope, a current working revision and recovery point. Apply absolute values to the working target, verify dependencies and obtain complete current results. An isolated trial's results alone cannot certify the working revision. If verification fails, reconcile the actual state and restore only within authority. Return applied differences and outstanding risks. A search never starts from a request to meet requirements only.
