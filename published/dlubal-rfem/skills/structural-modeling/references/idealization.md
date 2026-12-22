# Choose a representation by load path

Start with the current parametric building or the scoped native structure. Read units, tolerance, coordinate transform, effective dimensions, directional axes or mid-surfaces, restraints, contact evidence and repeated families. Account for each record as resisting, interface, weight only, reference or intentionally excluded with reason. Trace gravity and lateral paths separately. A repeated missing screw in a schematic model is not proof of a broken load path. A missing support or a deliberate movement joint needs its own decision.

| Evidence | Prefer | Reconsider when |
|---|---|---|
| Continuous host with branches | One logical member. Use a node on member or line where appropriate. Verify actual connectivity | Material, section, internal release or geometry changes require segments. Keep ordered intervals and an appropriate member set. FE mesh divisions are separate |
| Curved centerline | Native arc or curve, with local frames at ends | Compare chord error, tangent, length and section rotation. Use traced segments when native representation is inadequate |
| Panels, walls, shells, solids | Physical surfaces, edges, openings, contacts and compatible mesh | Do not replace a member roof by fictitious load panels or discard real diaphragm stiffness |
| Braces, cables, trusses | Select axial, tension, compression or beam behavior from the mechanism | Check load reversal, slack, initial stress and inherent releases |
| Mixed material or moving interface | Explicit interface, coupling, line or nodal release as needed | Avoid duplicate kinematics and unintentional restraints |

## Joint decision

1. Locate the physical end, transfer point and analytical reference independently. For a simple joint try a common or host node. Test the effect of collapsing offsets on length, moments and secondary forces relative to the section and span. No universal distance cutoff.
2. Where consequential, prefer a native eccentricity. Specify frame, signed vector, section dependence, local orientation and hinge side. Use a rigid region or coupling for genuine spatial transfer. Represent each path once.
3. Decide three translations and three rotations independently as continuous, released, elastic or nonlinear. A rigid arm does not determine end fixity. Missing input is not a zero spring. Read actual assignments at both ends, supports, degrees of freedom and directions.
4. Share definitions only within equivalent families. For research select an explicit representative boundary from defensible evidence. If two credible boundaries change the conclusion compare the discriminating case or ask about intent. Do not stabilize by inventing restraints. Exclude fastener sizing, group reduction, welds and anchors unless explicitly requested. Report interface demands when calculated.
5. Return hosts, stations, geometry, native references, assumptions, applicability and dependencies. Stop at the model when only conversion was requested.
