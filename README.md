# OpenDesign plugin sources

[`dlubal-rhino`](plugins/dlubal-rhino/README.md) is a development-source pure skill package for guiding Rhino-to-RFEM structural modelling. It uses the separately managed Rhino and RFEM connectors; a development source is not an installed or published package.

## Source layout

| Directory | Contents |
| --- | --- |
| `plugins/<id>/` | One `plugin.json` owns identity and version. Add a README and only the components the plugin provides. |
| `skills/<name>/` inside a plugin | A `SKILL.md` matching the folder name, plus its referenced resources. Pure skill packages need no Connector. |
| `assets/` and `agents/` inside a plugin | Static presentation files and declared roles. Keep local caches, virtual environments, secrets and links out of copied resources. |
| `connector/` inside a plugin | Independently locked Python project with its own source and tests. Rhino also maintains its native Bridge. |
| `schemas/` | Byte-exact public exports pinned by the contract inventory. |
| `published/<id>/` | Immutable portable views generated from approved release assets. |

Use Python 3.12 for the root scripts. Each provider and the synthetic fixture has its own environment. No root virtual environment is required.

```powershell
python -B -m unittest discover -s tests -v
```

Build a candidate outside this checkout in a fresh directory. The packager validates Windows path names and checks the signed inventory before projecting the portable view. It streams large runtime files. [Release instructions](docs/releasing.md) cover the inputs, signer roles and publishing steps.

Import public exported contracts with `python -B scripts/import_contracts.py <host-native-owner> <agent-owner> schemas --host-contract-schema <v3-owner> --configuration-schema <configuration-owner> --official-schema <official-1.0.0-copy>`. Inputs are explicit exported files; no runtime import is required. The original three positional arguments also work. The importer copies original bytes and generates `schemas/owner-contracts.json` with owner references, versions and fresh SHA-256 digests. Fixed schema copies use `-text` checkout attributes.

Installation, discovery and execution are separate. The local agent runtime installs signed packages, manages preferences and opens MCP sessions. Each Connector adapts its own application and validates its calls. A Windows credential is requested only for a capability that requires it. Static Skills and a successful metadata probe grant no additional permissions.

The signed `.agents/plugins/marketplace.snapshot.json` binds each approved release to its portable files. Discovery uses `./published/<id>` in the same tree. Runtime binaries and Yak assets belong to the signed installation package. Changing development sources never publishes an update.

Independent Windows CI prepares only each selected project's own frozen environment. Present Connector projects run their package checks; absent projects are explicitly reported as `notPresent`, not as passes. The Rhino job builds and tests the native projects before Python integration tests. These are controlled component checks, not real Rhino engineering acceptance. Root checks verify exported contracts, artifact integrity, approved published views and signature scopes. Remote Actions results must be checked at the actual pushed commit; skipped live checks are not passes. The default manual candidate workflow validates/builds only; public Actions artifact uploads are restricted to synthetic fixture evidence. See [releasing.md](docs/releasing.md) for generator commands, signing inputs and final publication boundaries.

Never add credentials, private signing keys, business models, cache/runtime data or binaries to public source. See [AGENTS.md](AGENTS.md) for owner and verification boundaries.

The internal fixture lives at `tests/fixtures/fixture-engineering/`. From its `connector/`, run `uv sync --frozen --extra test --extra build` and `uv run --frozen --extra test python -B -m pytest -q`. Its independent builder stages a real locked Windows embedded CPython runtime and MCP declarations; it does not produce a signed release here. Startup version 2 metadata mode rejects calls; execution mode uses only isolated synthetic state. The fixture identity and test signer never enter Stable or production trust, and it provides no RFEM/Rhino readiness or engineering correctness evidence.
