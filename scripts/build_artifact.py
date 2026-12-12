"""Standard-library release orchestration; fixture runtime stays independent."""
import argparse
from pathlib import Path
import subprocess
import os
import re
import shutil
import time
import zipfile

try:
    from .presentation_assets import validate_assets
    from .verify_artifact import canonical, digest, discover, file_digest, read_json, release_identity, resource_path, safe_error_category, safe_path
except ImportError:
    from presentation_assets import validate_assets
    from verify_artifact import canonical, digest, discover, file_digest, read_json, release_identity, resource_path, safe_error_category, safe_path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests/fixtures/fixture-engineering"


def generated_input(plugin_root, *, release_sequence):
    data = (plugin_root / "plugin.json").read_bytes()
    return {"generatedFrom": "../plugin.json", "rootSha256": digest(data), "releaseIdentity": release_identity(read_json(data), release_sequence=release_sequence)}


def _check_path(path):
    if path.is_symlink() or path.is_junction():
        raise ValueError("reparseSource")
    if not path.is_dir() and not path.is_file():
        raise ValueError("missingSource")


def _walk(root):
    """Check each folder before descending into it, including Windows junctions."""
    _check_path(root)
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            _check_path(path)
            if path.is_dir():
                pending.append(path)
            yield path


def check_source_closure(plugin_root):
    connector = plugin_root / "connector"
    for path in (plugin_root, plugin_root / "plugin.json", connector):
        _check_path(path)
    identity = read_json((plugin_root / "plugin.json").read_bytes())
    module = identity["extensions"]["io.github.xiaoyugan666.native"]["module"].split(".")
    if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", part) for part in module):
        raise ValueError("unsafeProviderModule")
    source_root = connector / "src"
    if source_root.exists() or source_root.is_symlink() or source_root.is_junction():
        _check_path(source_root)
        if (connector / module[0]).exists():
            raise ValueError("ambiguousProviderSource")
    else:
        source_root = connector
    for path in _walk(source_root / module[0]):
        safe_path(path.relative_to(source_root).as_posix())
    for name in ("pyproject.toml", "uv.lock"):
        _check_path(connector / name)
    for name in ("skills", "agents", "assets", "LICENSE.upstream"):
        component = plugin_root / name
        if component.exists() or component.is_symlink() or component.is_junction():
            if name == "LICENSE.upstream":
                _check_path(component)
                continue
            for path in _walk(component):
                resource_path(path.relative_to(plugin_root).as_posix())
    validate_assets(plugin_root, identity)


def _staged_files(root):
    files = []
    folded = set()
    for path in _walk(root):
        name = path.relative_to(root).as_posix()
        parts = safe_path(name)
        if parts[0] in {"skills", "agents", "assets"}:
            resource_path(name)
        if name.casefold() in folded:
            raise ValueError("invalidFileInventory")
        folded.add(name.casefold())
        if path.is_file() and name not in {"files.json", "release.json"}:
            files.append(path)
    return sorted(files)


def _write_archive(path, root, sources):
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for source in sorted(sources):
            name = source.relative_to(root).as_posix()
            with source.open("rb") as stream, archive.open(name, "w") as target:
                shutil.copyfileobj(stream, target, 256 * 1024)
            archive.getinfo(name).external_attr = 0o100644 << 16


def check_release_inputs(plugin_root: Path, *, release_sequence: int):
    expected_input = canonical(generated_input(plugin_root, release_sequence=release_sequence))
    if plugin_root != FIXTURE.resolve():
        targets = [plugin_root / "packaging/release-input.json"]
        provider_input = plugin_root / "connector/packaging/release-input.json"
        if provider_input.exists():
            targets.append(provider_input)
        for target in targets:
            if target.read_bytes() != expected_input:
                raise ValueError("providerRootInputsMismatch")


def build_artifact(plugin_root: Path, output_dir: Path, *, release_sequence: int, cache_dir: Path | None = None) -> Path:
    _check_path(plugin_root)
    plugin_root = plugin_root.resolve(strict=True)
    output_dir = output_dir.resolve()
    if output_dir.is_relative_to(ROOT) or output_dir.is_relative_to(plugin_root) or output_dir.exists():
        raise ValueError("outputMustBeFreshAndOutsideRepository")
    check_source_closure(plugin_root)
    check_release_inputs(plugin_root, release_sequence=release_sequence)
    tool_python = plugin_root / "connector/.venv/Scripts/python.exe"
    environment = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "TEMP", "TMP", "PATH", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "ProgramFiles(x86)") if k in os.environ}
    fixture = plugin_root == FIXTURE.resolve()
    command = [str(tool_python), "-B", "-m", "scripts.build_fixture", "--output", str(output_dir)] if fixture else [str(tool_python), "-B", "-m", "scripts.build_plugin", "--plugin-root", str(plugin_root), "--stage-only", "--output", str(output_dir), "--cache", str(cache_dir or plugin_root / "connector/cache/downloads")]
    subprocess.run(command, cwd=plugin_root / "connector", env=environment, check=True, capture_output=True, timeout=600)
    return _finish_staged_artifact(plugin_root, output_dir, tool_python, environment, fixture, release_sequence=release_sequence)


def _finish_staged_artifact(plugin_root, output_dir, tool_python, environment, fixture, *, release_sequence):
    """One mandatory finalization path; existing stages are reused only by tests."""
    staged = output_dir / "artifact"
    _check_path(staged)
    for name in ("plugin.json", "release.json", "files.json", "tool-preview.json", "README.md"):
        path = staged / name
        if path.is_symlink() or path.is_junction():
            raise ValueError("reparseSource")
    manifest = (staged / "plugin.json").read_bytes()
    identity = read_json(manifest)
    if manifest != (plugin_root / "plugin.json").read_bytes():
        raise ValueError("rootChangedDuringBuild")
    release = release_identity(identity, release_sequence=release_sequence)
    release["connectorBuildId"] = read_json((staged / ("fixture-build.json" if fixture else "connector-build.json")).read_bytes())["connectorBuildId"]
    # The public startup/MCP probe needs only this provisional release identity.
    (staged / "release.json").write_bytes(canonical(release))
    observed = discover(staged)
    preview = observed["preview"]
    if preview != read_json((staged / "tool-preview.json").read_bytes()):
        raise ValueError("typedStagedCatalogMismatch")
    (staged / "tool-preview.json").write_bytes(canonical(preview))
    if fixture:
        (staged / "README.md").write_bytes(
            ("# Internal fixture\n\nSynthetic test artifact only; never authorizes Stable publication.\n"
             "Standard clients may read workflow skills. Native MCP tools require the compatible Windows Host; "
             "metadata mode lists tools and refuses execution. No engineering software or credential is used.\n").encode()
        )
    sources = _staged_files(staged)
    files = [
        {"path": p.relative_to(staged).as_posix(), "byteLength": p.stat().st_size, "sha256": file_digest(p)}
        for p in sources
    ]
    inventory = canonical({"schemaVersion": 1, "files": files})
    (staged / "files.json").write_bytes(inventory)
    release.update(toolCatalogDigest=digest(canonical(preview)), filesDigest=digest(inventory), sbomDigest=file_digest(staged / "sbom.spdx.json"))
    (staged / "release.json").write_bytes(canonical(release))
    archive_path = output_dir / f"{identity['name']}-{identity['version']}-{release['artifactVariantId']}.zip"
    _write_archive(archive_path, staged, [*sources, staged / "files.json", staged / "release.json"])
    now = int(time.time())
    candidate = {"release": release, "archive": {"url": "https://example.invalid/internal-fixture/" + archive_path.name, "byteLength": archive_path.stat().st_size, "sha256": file_digest(archive_path)}, "publisherKeyId": "internal-fixture-test", "notBefore": now - 60, "expiresAt": now + 3600, "revoked": False}
    receipt = output_dir / "unsigned-receipt.json"
    receipt.write_bytes(canonical(candidate))
    # Independently extract final bytes in the fixture's tool environment.
    subprocess.run([str(tool_python), "-B", str(ROOT / "scripts/verify_artifact.py"), str(archive_path), str(receipt), str(ROOT / "schemas"), "--unsigned"], cwd=ROOT, env=environment, check=True, capture_output=True, timeout=300)
    return archive_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plugin_root", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--generate-release-input", action="store_true")
    parser.add_argument("--release-sequence", type=int, required=True)
    args = parser.parse_args()
    try:
        if args.generate_release_input:
            data = canonical(generated_input(args.plugin_root, release_sequence=args.release_sequence))
            targets = [args.plugin_root / "packaging/release-input.json"]
            if (args.plugin_root / "connector/packaging/release-input.json").exists():
                targets.append(args.plugin_root / "connector/packaging/release-input.json")
            for target in targets:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                print(target)
        else:
            if not args.output:
                parser.error("--output required")
            print(build_artifact(args.plugin_root, args.output, release_sequence=args.release_sequence, cache_dir=args.cache))
    except Exception as error:
        parser.exit(1, "artifactBuildFailed:" + safe_error_category(error) + "\n")


if __name__ == "__main__":
    main()
