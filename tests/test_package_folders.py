"""Release folders, including the independently installed skills package."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from scripts import build_artifact, build_skill_artifact, verify_artifact


class PackageFolderTests(unittest.TestCase):
    def test_staged_workflow_resources_match_inventory(self):
        import hashlib
        import shutil

        for package, counts in (("rhino", (2, 3)), ("dlubal-rfem", (4, 2))):
            source = Path(__file__).resolve().parents[1] / "plugins" / package
            with tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                expected = {}
                for group in ("skills", "agents"):
                    for path in (source / group).rglob("*"):
                        if not path.is_file():
                            continue
                        relative = path.relative_to(source)
                        if path.suffix != ".md":
                            # Programs are signed resources, just like the workflow that uses them.
                            self.assertEqual(group, "skills", relative)
                            self.assertGreaterEqual(len(relative.parts), 4, relative)
                            self.assertEqual(relative.parts[2], "scripts", relative)
                            self.assertTrue((source / group / relative.parts[1] / "SKILL.md").is_file())
                        self.assertFalse(path.name.endswith(".zh.md"))
                        expected[relative] = hashlib.sha256(path.read_bytes()).digest()
                    shutil.copytree(source / group, root / group)
                staged = {file.relative_to(root): hashlib.sha256(file.read_bytes()).digest()
                          for file in build_artifact._staged_files(root)}
                self.assertEqual(staged, expected)
                self.assertEqual((len(list(root.glob("skills/*/SKILL.md"))),
                                  len(list(root.glob("agents/*.md")))), counts)

    def test_package_names_must_be_usable_on_the_installation_volume(self):
        for char in '<>"|?*\0\x1f':
            with self.subTest(char=char), self.assertRaises(ValueError):
                verify_artifact.safe_path("skills/sample/a" + char + "b.md")
        self.assertEqual(verify_artifact.safe_path("skills/sample/说明.md")[-1], "说明.md")

    def test_output_never_overwrites_existing_content(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            original = root / "README.md"
            original.write_bytes(b"keep")
            data = io.BytesIO()
            with zipfile.ZipFile(data, "w") as archive:
                archive.writestr(original.name, b"replace")
            with self.assertRaises((FileExistsError, ValueError)):
                verify_artifact.extract(data, root)
            self.assertEqual(original.read_bytes(), b"keep")

    def test_inventory_is_validated_before_extracting_any_member(self):
        for other in ("DOCS/FIRST.MD", "docs", "docs/first.md/second.md"):
            with self.subTest(other=other), tempfile.TemporaryDirectory() as folder:
                data = io.BytesIO()
                with zipfile.ZipFile(data, "w") as archive:
                    archive.writestr("docs/first.md", b"unused")
                    archive.writestr(other, b"invalid")
                with self.assertRaises(ValueError):
                    verify_artifact.extract(data, Path(folder))
                self.assertEqual(list(Path(folder).iterdir()), [])

    def test_skill_bundle_cannot_include_local_development_files(self):
        for name in (".env.local", ".git/index", "__pycache__/script.pyc", "credentials/key.pfx", ".venv/pyvenv.cfg", ".ruff_cache/info"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                resource = root / "skills/example" / name
                resource.parent.mkdir(parents=True)
                resource.write_bytes(b"local data")
                with self.assertRaises(ValueError):
                    build_skill_artifact.capture(root)

    def test_connector_copied_resources_have_the_same_rules(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "connector/src/sample").mkdir(parents=True)
            (root / "connector/pyproject.toml").touch()
            (root / "connector/uv.lock").touch()
            (root / "plugin.json").write_text(json.dumps({
                "extensions": {verify_artifact.NAMESPACE: {"module": "sample"}}
            }), encoding="utf-8")
            for name in ("skills/example/.env", "agents/.git/config", "assets/.venv/local"):
                with self.subTest(name=name), patch.object(build_artifact, "validate_assets"):
                    leaked = root / name
                    leaked.parent.mkdir(parents=True)
                    leaked.touch()
                    with self.assertRaises(ValueError):
                        build_artifact.check_source_closure(root)
                    leaked.unlink()
                    leaked.parent.rmdir()

    def test_streamed_archive_is_identical_to_the_deterministic_release_format(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            large = root / "binary"
            large.write_bytes(bytes(range(256)) * 32768)
            small = root / "skills/sample/说明.md"
            small.parent.mkdir(parents=True)
            small.write_bytes("说明".encode())
            expected = io.BytesIO()
            with zipfile.ZipFile(expected, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for path in sorted([small, large]):
                    item = zipfile.ZipInfo(path.relative_to(root).as_posix())
                    item.compress_type = zipfile.ZIP_DEFLATED
                    item.external_attr = 0o100644 << 16
                    archive.writestr(item, path.read_bytes(), compresslevel=9)
            output = root / "bundle.zip"
            envelope = {"byteLength": len(expected.getvalue()), "sha256": verify_artifact.digest(expected.getvalue())}
            restored = root / "restored"
            restored.mkdir()
            with patch.object(Path, "read_bytes", side_effect=AssertionError("read whole file")):
                build_artifact._write_archive(output, root, [small, large])
                self.assertEqual(verify_artifact.file_digest(output), envelope["sha256"])
                verify_artifact.extract_verified(output, envelope, restored)
            self.assertEqual(verify_artifact.file_digest(restored / "binary"), verify_artifact.file_digest(large))
            self.assertEqual((restored / "skills/sample/说明.md").read_bytes(), small.read_bytes())

    def test_archive_receipt_is_checked_before_extraction(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "archive.zip"
            path.write_bytes(b"contents")
            with patch.object(verify_artifact, "extract") as extract:
                for size in (0, 1, 8, 100):
                    with self.subTest(size=size), self.assertRaisesRegex(ValueError, "archiveReceiptMismatch"):
                        verify_artifact.extract_verified(path, {"byteLength": size, "sha256": "invalid"}, root)
                extract.assert_not_called()
