# Plugin source boundaries

Development roots are `plugins/<id>/`. Each root `plugin.json` is the only human-maintained plugin identity (name, version, description, author). Derived release metadata and connector/Yak version fields must be generated from, or checked against, that root. Do not create a second identity catalog.

Each `plugins/<id>/connector/` owns its own Python project, lock, virtual environment, configuration, secrets and tests. The repository root is standard-library CLI tooling only: no root pyproject.toml, uv.lock or .venv. Use Python 3.12 with `-B`; CI will supply the CLI interpreter through setup-python. Do not import private Host/Agent runtime modules or sibling connectors.

Connectors own application adapters, typed tools, validation and software sessions. The OpenDesign agent runtime owns package installation, preferences, MCP sessions, tool selection and approval resumption. The desktop owns native lifecycle and credential writes. Keep these units independent through exported contracts and standard MCP. Never store application state here.

Only ship declared components. Reject reparse points, Windows path aliases, local caches and credential files before copying static resources. Test folder changes with `python -B -m unittest discover -s tests -p test_package_folders.py -v`. Retain the signed archive's exact bytes from validation through extraction.

`schemas/` contains fixed exported owner bytes. Change contracts at their authoritative Host or Agent owner, then run `scripts/import_contracts.py`; never edit copied fields or generate a parallel validator. `owner-contracts.json` is an automatically generated contract inventory, not plugin identity. Preserve .gitattributes byte rules and review fresh digests.

`published/` is an automatically generated approved Stable projection. Do not edit it or source formal discovery from current development roots. The generated `.agents/plugins/marketplace.json`, signed snapshot and `published/` contain only the explicitly approved Stable inputs. Development roots do not update that projection. Source structure alone does not prove client UI behavior. Keep `/published/** -text` and market byte rules intact; checkout conversion must not invalidate signed digests.

Generators consume signed receipts, caller-controlled signer/repository/package/time/revocation authorization and verified immutable artifact inventory; approval cannot be asserted by the receipt itself. Candidate outputs belong in ignored `dist/` or external temporary directories, never formal `published/` or market paths. CI uses independently frozen projects; absent real connectors report `notPresent`. Binary Actions uploads remain synthetic fixture evidence only. The explicitly manual, main-only signing job may retain public signed draft receipts and an isolated first-market review containing only standard manifests, signed portable Skills/static metadata, view inventories and public signatures after verification; it cannot upload real connector archives or create/publish Releases, tags, Stable views or market entries. It uses the existing `plugin-signing` Environment and its branch protection; a named Environment or successful key check is never final Stable publication approval.

Never commit credentials, private signing keys, .env, business models, runtime state, caches, binaries or absolute private machine paths. Review the explicit public file list before staging. JSON schema metadata and secret-slot field declarations contain no secret values.

A required API key gates connection to the external application. Installation can finish before configuration. Provider and real application acceptance are independent of schema checks.

Verify from this root: `python -B -m unittest discover -s tests -v`. Run each migrated connector's full checks from its own package when migration is authorized. Report real software and native acceptance separately. Stable public release requires the final publisher approval.
