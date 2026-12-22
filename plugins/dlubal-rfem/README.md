# RFEM plugin development source

`plugin.json` is the sole human-maintained plugin identity. This development root contains the independent [RFEM Connector](connector/README.md), its frozen dependency inputs, tests and build tooling. Migration provenance is recorded in [ORIGIN.md](connector/ORIGIN.md). This repository is the sole connector source owner; the duplicate main-repository connector has been retired. A development checkout is separate from an installed signed artifact.

The common repository builder stages a self-contained Windows artifact from these sources. It includes the root manifest, runtime, generated configuration/startup/lifecycle schemas, actual standard MCP declarations, inventory, SBOM and risk evidence. The typed configuration source owns the safe display annotations and required Dlubal secret declaration. The native extension requires the compatible Windows Host; other Agent Plugins clients can consume only their supported standard components, without a claim of portable engineering execution.

The managed entry starts FastMCP over local stdio. Its metadata mode lists the default twelve tools without a business key or an RFEM connection and refuses execution. Installation prepares the compatible SDK for the detected RFEM build. The host supplies a managed key, loopback settings and an isolated data directory. The connector checks the service version before engineering calls. SDK preparation, endpoint access, module licensing and successful engineering results are separate checks.

The signed manifest binds project file parameters, the Python program parameter, model identities and status lookup to their live tools. The connector journals a single operation per UUID across restarts. Long operations return a queryable running receipt. An unresolved change requires inspection of the original target before further work. See the [connector contract and tests](connector/README.md). Deterministic tests and unsigned development artifacts do not establish licensed software acceptance.

RFEM 0.1.1 and Marketplace sequence 1 were explicitly approved and published on 2026-10-20 after public asset and production Host verification. `published/` and formal Stable discovery are generated only from those approved immutable release inputs. Later development source changes do not update that view. Every future public Stable Release and Marketplace update still requires final publisher confirmation.

## Analysis and optimization

Use structural-analysis with rfem-analyst for adequacy and bounded corrections. For improvement studies delegate structural-optimization to rfem-optimizer. Keep trial changes on a separate verified model. Only the analyst may apply an authorized choice. Project programs can propose candidates. Verify structural effects in RFEM. Missing checks remain unresolved.

### Local project operations

Use `open_rfem_model` with a closed authorized project target. Use `save_rfem_model` with explicit destination, action and results intent. Verify file identity and retained results after reopening. Typed object operations and `run_rfem_script` can address the same verified GUID. Application scripts can have wider privileges than a project command. Keep the original protected, separate the trial from the working model, and verify real changes after execution.
