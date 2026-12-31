"""Test installation, release isolation and bundled demo behavior."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT/"scripts"/filename)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


release = module("release", "build-release.py")
installer = module("installer", "install-skill.py")


class ProjectTests(unittest.TestCase):
    def test_public_files_and_document_links(self):
        contents = release.read_files(ROOT)
        self.assertEqual(set(contents), set(release.RELEASE_FILES))
        self.assertEqual(len(release.manifest_for(contents)["files"]), len(contents))

    def test_installer_environment_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)/"codex"
            with patch.dict(os.environ, {"CODEX_HOME": str(home)}):
                self.assertEqual(installer.default_skills_dir(), home/"skills")
            target = installer.install(ROOT, home/"skills")
            self.assertTrue((target/"SKILL.md").exists())
            manifest = json.loads((target/"package-manifest.json").read_text(encoding="utf-8"))
            for entry in manifest["files"]:
                self.assertEqual(release.sha((target/entry["path"]).read_bytes()), entry["sha256"])
            sentinel = target/"user-notes.txt"; sentinel.write_text("keep", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "already exists"):
                installer.install(ROOT, home/"skills")
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "keep")

    def test_reproducible_archive_and_extracted_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            a, b = tmp/"a.zip", tmp/"b.zip"
            release.build(ROOT, a); release.build(ROOT, b)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with self.assertRaisesRegex(ValueError, "already exists"):
                release.build(ROOT, a)
            with ZipFile(a) as z:
                self.assertTrue(all(n.startswith(release.SKILL_NAME+"/") and ".." not in Path(n).parts for n in z.namelist()))
                self.assertFalse(any("__pycache__" in n or n.startswith(release.SKILL_NAME+"/local-data/") for n in z.namelist()))
                z.extractall(tmp/"extract")
            root = tmp/"extract"/release.SKILL_NAME
            self.assertEqual((root/"scripts/data-audit.py").read_bytes(), (ROOT/"scripts/data-audit.py").read_bytes())
            install = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(root/"scripts/install-skill.py"), "--skills-dir", str(tmp/"skills")], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(install.returncode, 0, install.stderr)

    def test_installed_audit_matches_all_bundled_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            installed = installer.install(ROOT, tmp/"skills")
            result = tmp/"result"
            command = [sys.executable, "-I", "-B", "-X", "utf8", str(installed/"scripts/data-audit.py"),
                       "audit", "--input", str(installed/"assets/demo/demo.xlsx"), "--map", str(installed/"assets/demo/demo-map.json"), "--out", str(result)]
            proc = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            analysis = json.loads((result/"analysis.json").read_text(encoding="utf-8"))
            expected = json.loads((installed/"assets/demo/expected.json").read_text(encoding="utf-8"))["expected"]
            actual = {(f["type"], f["group_a"], f["group_b"]) for f in analysis["findings"]}
            self.assertTrue(all(tuple(e) in actual for e in expected))
            self.assertEqual(analysis["status"], "complete_for_mapped_rules")
            verification = json.loads((result/"verification.json").read_text(encoding="utf-8"))
            self.assertTrue(verification["source_hash_unchanged"])

    def test_exact_target_directory_without_codex_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            target = tmp/"another agent"/"研究查重"
            unused = tmp/"must-not-be-used"
            env = dict(os.environ, CODEX_HOME=str(unused))
            process = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(ROOT/"scripts/install-skill.py"),
                                      "--target-dir", str(target)], env=env, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertTrue((target/"AGENTS.md").exists())
            self.assertTrue((target/"prompts/audit-request.md").exists())
            self.assertFalse(unused.exists())
            response = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(target/"scripts/data-audit.py"),
                                       "--json", "audit", "--input", str(target/"assets/demo/demo.xlsx"),
                                       "--map", str(target/"assets/demo/demo-map.json"), "--out", str(tmp/"result")],
                                      env=env, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(response.returncode, 0, response.stderr)
            self.assertTrue(json.loads(response.stdout)["ok"])

    def test_exact_destination_rejects_overwrite_and_source_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)/"generic-agent-skill"
            installer.install(ROOT, target_dir=target)
            marker = target/"user-data.txt"; marker.write_text("preserve", encoding="utf-8")
            with self.assertRaises(ValueError):
                installer.install(ROOT, target_dir=target)
            self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")
        with self.assertRaises(ValueError):
            installer.install(ROOT, target_dir=ROOT)

    def test_project_local_install_copies_only_allowlisted_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)/"project"
            for rel, data in release.read_files(ROOT).items():
                path = source/rel; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
            private = source/"local-data/private.txt"
            private.parent.mkdir(); private.write_text("not public", encoding="utf-8")
            destination = source/".agents/skills"/release.SKILL_NAME
            installer.install(source, target_dir=destination)
            self.assertTrue((destination/"SKILL.md").exists())
            self.assertFalse((destination/".agents").exists())
            self.assertFalse((destination/"local-data").exists())
            self.assertEqual(private.read_text(encoding="utf-8"), "not public")

    def test_no_argument_codex_install_remains_compatible(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, CODEX_HOME=str(Path(tmp)/"custom-codex-home"))
            process = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(ROOT/"scripts/install-skill.py")],
                                     env=env, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertTrue((Path(env["CODEX_HOME"])/"skills"/release.SKILL_NAME/"SKILL.md").exists())

    def test_install_destination_options_are_mutually_exclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            process = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(ROOT/"scripts/install-skill.py"),
                                      "--target-dir", str(Path(tmp)/"exact"), "--skills-dir", str(Path(tmp)/"parent")],
                                     capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(process.returncode, 2)
            self.assertFalse((Path(tmp)/"exact").exists())


class AgentResponseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def call(self, *arguments, expected_code=0):
        env = dict(os.environ)
        env.pop("CODEX_HOME", None)
        process = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(ROOT/"scripts/data-audit.py"), "--json", *map(str, arguments)],
                                 env=env, cwd=self.path, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(process.returncode, expected_code, process.stderr)
        response = json.loads(process.stdout)
        schema = json.loads((ROOT/"references/agent-response.schema.json").read_text(encoding="utf-8"))
        self.assertTrue(set(schema["required"]).issubset(response))
        self.assertFalse(set(response)-set(schema["properties"]))
        self.assertEqual(response["interface_version"], "1.0")
        self.assertEqual(response["rules_version"], "1.0.0")
        self.assertIs(response["ok"], expected_code == 0)
        self.assertTrue(all(isinstance(p, str) and Path(p).is_absolute() for p in response["outputs"].values()))
        return response

    def test_all_commands_use_json_and_absolute_output_paths(self):
        demo = self.call("demo", "--out", self.path/"demo with spaces")
        self.assertTrue(demo["synthetic"])
        inventory = self.call("inspect", "--input", demo["outputs"]["workbook"], "--out", self.path/"inventory.json")
        self.assertTrue(Path(inventory["outputs"]["inventory"]).exists())
        draft = self.call("draft-map", "--input", demo["outputs"]["workbook"], "--out", self.path/"draft.json")
        self.assertFalse(draft["reviewed"])
        self.assertFalse(json.loads(Path(draft["outputs"]["mapping"]).read_text(encoding="utf-8"))["reviewed"])
        result = self.call("audit", "--input", demo["outputs"]["workbook"], "--map", demo["outputs"]["mapping"], "--out", self.path/"result")
        self.assertEqual(result["status"], "complete_for_mapped_rules")
        self.assertEqual(len(result["outputs"]), 6)
        self.assertTrue(all(Path(p).is_file() for p in result["outputs"].values()))
        analysis = json.loads(Path(result["outputs"]["analysis"]).read_text(encoding="utf-8"))
        expected = json.loads(Path(demo["outputs"]["expected"]).read_text(encoding="utf-8"))["expected"]
        actual = {(f["type"], f["group_a"], f["group_b"]) for f in analysis["findings"]}
        self.assertTrue(all(tuple(e) in actual for e in expected))
        verification = json.loads(Path(result["outputs"]["verification"]).read_text(encoding="utf-8"))
        self.assertTrue(verification["original_values_and_formulas_unchanged"])

    def test_invalid_arguments_have_structured_failure(self):
        for arguments in ([], ["unknown-command"], ["audit"], ["inspect", "--input", "x.xlsx", "--out", "x.json", "--typo"]):
            with self.subTest(arguments=arguments):
                result = self.call(*arguments, expected_code=2)
                self.assertEqual(result["status"], "failed")
                self.assertEqual(result["error"]["code"], "invalid_arguments")
                self.assertIsNone(result["command"])
                self.assertEqual(result["outputs"], {})

    def test_invalid_input_returns_json_failure(self):
        result = self.call("inspect", "--input", self.path/"missing.xlsx", "--out", self.path/"inventory.json", expected_code=2)
        self.assertEqual(result["error"]["code"], "audit_failed")
        self.assertEqual(result["outputs"], {})

    def test_incomplete_mapping_is_not_success(self):
        mapping = json.loads((ROOT/"assets/demo/demo-map.json").read_text(encoding="utf-8"))
        mapping["groups"].pop(0)
        file = self.path/"incomplete-map.json"
        file.write_text(json.dumps(mapping), encoding="utf-8")
        result = self.call("audit", "--input", ROOT/"assets/demo/demo.xlsx", "--map", file, "--out", self.path/"result", expected_code=2)
        self.assertEqual(result["outputs"], {})
        self.assertTrue((self.path/"result/incomplete.json").exists())
        self.assertFalse((self.path/"result/review.xlsx").exists())

    def test_existing_output_failure_does_not_change_existing_files(self):
        file = self.path/"inventory.json"; file.write_text("keep", encoding="utf-8")
        result = self.call("inspect", "--input", ROOT/"assets/demo/demo.xlsx", "--out", file, expected_code=2)
        self.assertEqual(result["outputs"], {})
        self.assertEqual(file.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main(verbosity=2)
