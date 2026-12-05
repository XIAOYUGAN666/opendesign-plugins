---
name: building-exchange
description: Convert a verified building handoff into a paired native RFEM model or return actual, mapped RFEM changes for synchronization to the building.
metadata:
  display-name: Building Exchange
---

# Building Exchange

This skill owns the RFEM side of a building exchange. Use the installed Structural Modeling skill for native RFEM creation, edits, and verification. Treat the building handoff as project evidence. Verify it before interpreting or writing it.

## Start with the task

| Task | First action | Read |
| --- | --- | --- |
| Create or refresh an RFEM model from a building | Validate the building revision, pair, units, complete identity sets and evidence | [Accept a Building Handoff](references/accept-building-handoff.md) |
| Verify an existing pair or refresh its mapping | Read actual RFEM objects, construction-to-analysis references and saved revision | [Accept a Building Handoff](references/accept-building-handoff.md) |
| Return a manual or authorized RFEM edit | Compare actual current RFEM fields with the common baseline by physical identity | [Model Changes](references/model-changes.md) |
| Resume interrupted work | Check native state and prior receipts before retransmitting or writing | The reference for the current phase |

## Build the structural side

Read the verified building data and mapped holds. Resolve analysis-only decisions from evidence or an authorized idealization: node and host topology, transfer and releases, eccentricity, support degrees of freedom, and surface behavior. Return grouped questions with affected IDs and evidence when a consequential decision is open. Continue independent preparation. Pass resolved inputs to Structural Modeling. Verify the actual native mapping, saved revision, and section orientation and geometry before sending the result back.

## Return physical changes

Follow the comparison example in [Model Changes](references/model-changes.md). Reuse the native batch read method from Structural Modeling and adapt comparison code to the verified current mapping. Group native segments under the stable physical component ID. Report confirmed physical fields separately from analysis-only fields and conflicts. Include original and current values, units, frame, affected dependencies and actual object references. Keep both baseline revisions and the current source revision.

## Coordinate and hand off

If coordinating, delegate to the RFEM analyst with the pair, requested outcome, source revision, complete data reference or checked batches, and expected save or readback receipts. Release a verified mapping for a forward build or verified differences for a return. The Rhino Structural Exchange skill consumes those results when the user requests a building update. Maintain the common baseline only after reading both sides back. Model flow completes at native model and exchange verification.
