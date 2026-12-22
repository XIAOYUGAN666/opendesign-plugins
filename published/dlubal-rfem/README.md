# Dlubal RFEM Connector

This package serves twelve Dlubal RFEM tools by default over local MCP stdio. It includes the
RFEM source from [Dlubal MCP 1.0.28](ORIGIN.md). The signed OpenDesign entry uses
the official tool registry and keeps the execution journal in plugin data.

In OpenDesign, select `rfem-analyst` or delegate a search to `rfem-optimizer`.
Both roles may request the plugin tools, project files, execution and public
references. Only delegated, available and authorized capabilities can run.

New model writes update matching RFEM-seeded defaults inside the model they just
created. `get_rfem_execution` returns the recorded operation state and model GUID
even when the operation failed. Inspect that exact model before deciding how to
recover a partial write.

## Managed Python and receipts

The managed entry uses the standard local script setting. An explicit
`DLUBAL_MCP_ALLOW_SCRIPTS=false` at process startup removes the tool and a
direct call reports `scriptsDisabled`. Host tool preferences and approvals
apply independently. Remote serving keeps its own defaults. Metadata mode
lists tools but refuses calls. Missing setup, missing credentials, restricted
service access, quota and build mismatch stop dispatch.

`run_rfem_script` runs connector Python through the matched SDK. Its objects
are `app`, `rfem`, `common` and `math`. It accepts inline code or code resolved
by the authorized host before dispatch. Inspect installed SDK names first.
The restricted builtins and syntax checks offer no OS isolation. Treat every
script as a possible write and observe the user's target and file limits.
On an existing model pass its `model_guid` or reuse an already bound
`context_id`. Without a target, list model identities or create an authorized
new model. Switch targets in a separate authorized operation.

Supply one lowercase, hyphenated UUID per operation. Pass model GUIDs in the
same format. A tool with an optional ID generates one when absent. A rejected
submission retains the valid request ID, records no model change and does
not replace earlier receipts. An invalid status lookup cannot settle a write.
Reusing an accepted UUID with identical input
retrieves the same journal record. Changed input, context or endpoint is
rejected. Managed submissions wait up to one second for worker completion
after admission. The worker keeps its connection while running. Poll
`get_rfem_execution` with the original `execution_id`. A busy submission
identifies the outstanding `active_execution_id`. A dropped connection after
a mutation can leave an unknown outcome. Never replay it. Check the model
and reconcile the journal first.

Receipts retain the action, state, observed GUID, mutation attempt and
bounded output. Script receipts add the program SHA-256, Python version, SDK
version and prepared build. Failures report a category and caller position
when known. The journal keeps at most 64 Ki characters of printed output per
operation and retains output for the latest 256 completed operations. Use
compact evidence and paged result queries. Never print secrets, private
paths or source. A successful script or solve does not establish adequacy.

Install RFEM 6 before installing the plugin. Installation prepares a private
Python 3.12 environment for the newest installed RFEM, even when RFEM is closed.
The installer checks the exact RFEM build against Dlubal's PyPI SDK compatibility
metadata and caches the checked wheel. Start RFEM with its API enabled and save
the API address, port and Dlubal API Key in the plugin settings. The default is
`127.0.0.1:9000`. The application-version/SDK binding is established during
installation. If the RFEM software update requires a different SDK, uninstall
and reinstall the plugin.

```powershell
uv sync --frozen --extra test --python 3.12.10
uv lock --check
uv run --frozen --extra test python -B -m pytest -q
uv run --frozen --extra test ruff check dlubal_mcp tests scripts
uv run --frozen --extra test python -m mypy --follow-imports=silent dlubal_mcp/plugin_stdio.py dlubal_mcp/setup.py dlubal_mcp/sdk.py
pwsh -NoProfile -File scripts/build-plugin.ps1 -ReleaseSequence <publisher-counter> -OutputDirectory <fresh-external-directory> -CacheDirectory <ignored-cache-directory>
pwsh -NoProfile -File scripts/verify-plugin.ps1 -Artifact <built-zip>
```

Generate the release inputs from the root `plugin.json` before building. The
archive contains the embedded interpreter, dependency lock, signed-input
inventory, candidate configuration schema, SBOM and tool preview. The common
verifier launches the actual stdio binary and compares its MCP tool declarations
against the preview. Staging and the local verifier share a required tool and
script contract check. Set `RFEM_PLUGIN_ARTIFACT` to the isolated unsigned ZIP
to include the private-runtime test. Candidate signing and Stable publication
use the existing repository release process.

## Analysis and optimization

Use structural-analysis with rfem-analyst for adequacy and bounded corrections. For improvement studies delegate structural-optimization to rfem-optimizer. Keep trial changes on a separate verified model. Only the analyst may apply an authorized choice. Project programs can propose candidates. Verify structural effects in RFEM. Missing checks remain unresolved.

### Local project operations

Open only an authorized closed project target with `open_rfem_model`. Use
`save_rfem_model` with create, update or save_as and explicit results intent.
Both receive the host's one-use project reference. Verify file identity
and retained results on disk. Use complete objects for typed writes and
read back after changes. Keep trial persistence and working-model adoption
under separate grants.
