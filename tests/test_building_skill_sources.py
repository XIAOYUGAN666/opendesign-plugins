import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "plugins"


class WorkflowTests(unittest.TestCase):
    def test_resources(self):
        for name, expected, roles in [
            ("rhino", {"parametric-modeling", "structural-exchange"}, 3),
            ("dlubal-rfem", {"building-exchange", "structural-modeling",
                             "structural-analysis", "structural-optimization"}, 2),
        ]:
            root = ROOT / name
            self.assertEqual({x.name for x in (root / "skills").iterdir() if x.is_dir()}, expected)
            agents = list((root / "agents").glob("*.md"))
            self.assertEqual(len(agents), roles)
            for agent in agents:
                if name == "rhino":
                    self.assertIn("mcp__rhino__get_modeling_guidance", agent.read_text("utf8"))
            for skill in expected:
                folder = root / "skills" / skill
                todo = [folder / "SKILL.md"]
                self.assertLessEqual(todo[0].stat().st_size, 8000)
                seen = set()
                while todo:
                    file = todo.pop()
                    if file in seen:
                        continue
                    self.assertTrue(file.is_relative_to(folder))
                    seen.add(file)
                    for link in re.findall(r"\]\(([^)]+)\)", file.read_text("utf8")):
                        if ".md" in link and "://" not in link:
                            todo.append((file.parent / link.split("#")[0]).resolve())
                self.assertEqual(seen, set(folder.rglob("*.md")))

    def test_profile(self):
        root = ROOT / "rhino/skills/parametric-modeling/references/catalog"
        files = list(root.glob("[0-9]*.md"))
        self.assertEqual(len(files), 11)
        keys = re.findall(r"^\| (\w+) \|", (root/"fields.md").read_text("utf8"), re.M)[1:]
        self.assertEqual((len(keys), len(set(keys))), (206, 206))
        categories, leaves = set(), set()
        for file in files:
            for line in file.read_text("utf8").splitlines():
                if line.startswith("## "):
                    category = line.split(" · ")[1]
                    categories.add(category)
                if line.startswith("| ") and "::" in line.split("|")[1] and "Type::Subtype" not in line:
                    path = category + "::" + line.split("|")[1].strip()
                    self.assertEqual(len(path.split("::")), 4)
                    self.assertNotIn("Unknown", path)
                    self.assertNotIn(path, leaves)
                    leaves.add(path)
        self.assertEqual(len(categories), 79)
        self.assertTrue(leaves)

    def test_native_guides(self):
        folder = ROOT / "rhino/connector/src/rhino_mcp/guides"
        self.assertEqual({f.stem for f in folder.glob("*.md")}, {
            "overview", "transforms", "planar_regions", "organization", "verification", "recovery"
        })
