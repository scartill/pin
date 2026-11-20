import unittest
from pathlib import Path
import shutil
import tempfile

from click.testing import CliRunner
from pin_memory.server import (
    cli,
    PIN_START_MARKER,
    PIN_STOP_MARKER,
    MemoryManager,
    _parse_workspace_names,
    _validate_workspace_name,
    build_fragment,
    install_instructions,
    upsert_fragment,
)


class TestMemoryManager(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp())
        self.manager = MemoryManager()
        # Override directories to use our temp dir
        self.manager.global_dir = self.test_dir / "global"
        self.manager.workspaces_root = self.test_dir / "workspaces"
        self.manager.project_dir = self.test_dir / "project"

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_read_factoids_behavior(self):
        """Verify _read_factoids returns stripped content via _get_factoids."""
        target = self.test_dir / "test_read"
        target.mkdir()

        f1 = target / "fact1.md"
        f1.write_text("  content with spaces  ", encoding="utf-8")

        f2 = target / "fact2.md"
        f2.write_text("content2\n", encoding="utf-8")

        # _read_factoids should return list of stripped contents
        factoids = self.manager._read_factoids(target)
        self.assertEqual(factoids, ["content with spaces", "content2"])

    def test_get_factoids_behavior(self):
        """Verify _get_factoids strips content and handles names."""
        target = self.test_dir / "test_get"
        target.mkdir()

        f1 = target / "fact1.md"
        f1.write_text("  content with spaces  ", encoding="utf-8")

        # _get_factoids should return list of dicts with stripped content
        results = self.manager._get_factoids(target)
        self.assertEqual(results, [{"name": "fact1", "content": "content with spaces"}])

    def test_recall_uses_read_factoids(self):
        """Verify recall includes all factoids from global and project."""
        self.manager.global_dir.mkdir(parents=True)
        self.manager.project_dir.mkdir(parents=True)

        (self.manager.global_dir / "g1.md").write_text("global fact", encoding="utf-8")
        (self.manager.project_dir / "p1.md").write_text(
            "project fact", encoding="utf-8"
        )

        output = self.manager.recall()
        self.assertIn("global fact", output)
        self.assertIn("project fact", output)
        self.assertEqual(output, "global fact\n\nproject fact")

    def test_strip_frontmatter_removes_yaml_block(self):
        """Verify _strip_frontmatter removes YAML frontmatter from content."""
        text = "---\ntitle: Test\ndate: 2024-01-01\n---\nActual content here."
        result = MemoryManager._strip_frontmatter(text)
        self.assertEqual(result, "Actual content here.")

    def test_strip_frontmatter_no_frontmatter(self):
        """Verify _strip_frontmatter leaves content without frontmatter unchanged."""
        text = "Just regular content.\nNo frontmatter here."
        result = MemoryManager._strip_frontmatter(text)
        self.assertEqual(result, text)

    def test_strip_frontmatter_only_strips_at_start(self):
        """Verify --- in the middle of content is not treated as frontmatter."""
        text = "Some content\n---\nmiddle separator\n---\nmore content"
        result = MemoryManager._strip_frontmatter(text)
        self.assertEqual(result, text)

    def test_strip_frontmatter_empty_frontmatter(self):
        """Verify empty frontmatter block is stripped."""
        text = "---\n---\nContent after empty frontmatter."
        result = MemoryManager._strip_frontmatter(text)
        self.assertEqual(result, "Content after empty frontmatter.")

    def test_get_factoids_strips_frontmatter(self):
        """Verify _get_factoids strips YAML frontmatter from file content."""
        target = self.test_dir / "test_fm"
        target.mkdir()

        f1 = target / "with_fm.md"
        f1.write_text(
            "---\ntitle: My Factoid\n---\nThe actual factoid content.",
            encoding="utf-8",
        )

        f2 = target / "without_fm.md"
        f2.write_text("Plain content, no frontmatter.", encoding="utf-8")

        results = self.manager._get_factoids(target)
        self.assertEqual(len(results), 2)
        self.assertEqual(
            results[0], {"name": "with_fm", "content": "The actual factoid content."}
        )
        self.assertEqual(
            results[1],
            {"name": "without_fm", "content": "Plain content, no frontmatter."},
        )

    def test_recall_strips_frontmatter(self):
        """Verify recall returns content with frontmatter stripped."""
        self.manager.global_dir.mkdir(parents=True)

        (self.manager.global_dir / "fact.md").write_text(
            "---\ntags: [important]\n---\nRemember this.", encoding="utf-8"
        )

        output = self.manager.recall()
        self.assertEqual(output, "Remember this.")

    def test_parse_workspace_names(self):
        """Verify _parse_workspace_names normalises, validates, and deduplicates."""
        self.assertEqual(
            _parse_workspace_names("alpha, beta, alpha", allow_empty=True),
            ["alpha", "beta"],
        )
        self.assertEqual(
            _parse_workspace_names("  alpha , , beta  ", allow_empty=True),
            ["alpha", "beta"],
        )
        self.assertEqual(_parse_workspace_names("", allow_empty=True), [])
        self.assertEqual(_parse_workspace_names(None, allow_empty=True), [])

    def test_parse_workspace_names_rejects_invalid(self):
        """Verify _parse_workspace_names rejects path-traversal characters."""
        for invalid in ["../escape", "a/b", "a\\b", "dot..dot"]:
            with self.assertRaises(ValueError):
                _parse_workspace_names(invalid, allow_empty=True)

    def test_parse_workspace_names_disallows_empty_when_requested(self):
        """Verify _parse_workspace_names can be told to reject empty entries."""
        with self.assertRaises(ValueError):
            _parse_workspace_names("alpha,,beta", allow_empty=False)

    def test_validate_workspace_name(self):
        """Verify _validate_workspace_name accepts and rejects names correctly."""
        self.assertEqual(_validate_workspace_name("valid-name_1"), "valid-name_1")
        for invalid in ["", "/etc", "..", "a/b", "a\\b", "a,b"]:
            with self.assertRaises(ValueError):
                _validate_workspace_name(invalid)

    def test_pin_to_multiple_workspaces(self):
        """Verify pin writes the same factoid to multiple workspaces."""
        output = self.manager.pin("multi_fact", "content", "workspace/alpha,beta")
        self.assertIn("alpha", output)
        self.assertIn("beta", output)

        alpha_path = self.manager.workspaces_root / "alpha" / "multi_fact.md"
        beta_path = self.manager.workspaces_root / "beta" / "multi_fact.md"
        self.assertTrue(alpha_path.exists())
        self.assertTrue(beta_path.exists())
        self.assertEqual(alpha_path.read_text(encoding="utf-8"), "content")
        self.assertEqual(beta_path.read_text(encoding="utf-8"), "content")

    def test_pin_deduplicates_workspaces(self):
        """Verify pin deduplicates repeated workspace names."""
        output = self.manager.pin("dedup", "x", "workspace/alpha,alpha")
        self.assertNotIn("alpha", output.split("alpha")[1:][0])
        self.assertEqual(
            output, "Factoid 'dedup' pinned to 'alpha' successfully."
        )

    def test_pin_rejects_empty_workspace_entries(self):
        """Verify pin rejects empty workspace entries and makes no writes."""
        output = self.manager.pin("no_write", "x", "workspace/alpha,")
        self.assertTrue(output.startswith("Error:"))
        self.assertFalse(
            (self.manager.workspaces_root / "alpha" / "no_write.md").exists()
        )

    def test_pin_validates_inputs_before_writes(self):
        """Verify invalid workspace names do not create directories."""
        output = self.manager.pin("no_escape", "x", "workspace/alpha,../escape")
        self.assertTrue(output.startswith("Error:"))
        self.assertFalse(
            (self.manager.workspaces_root / "alpha" / "no_escape.md").exists()
        )

    def test_recall_multiple_workspaces_ordered(self):
        """Verify recall emits workspaces in supplied order and skips missing dirs."""
        self.manager.global_dir.mkdir(parents=True)
        self.manager.project_dir.mkdir(parents=True)
        (self.manager.global_dir / "g.md").write_text("global", encoding="utf-8")
        (self.manager.project_dir / "p.md").write_text("project", encoding="utf-8")

        alpha_dir = self.manager.workspaces_root / "alpha"
        beta_dir = self.manager.workspaces_root / "beta"
        alpha_dir.mkdir(parents=True)
        beta_dir.mkdir(parents=True)
        (alpha_dir / "a.md").write_text("alpha", encoding="utf-8")
        (beta_dir / "b.md").write_text("beta", encoding="utf-8")

        output = self.manager.recall("beta,alpha")
        self.assertEqual(output, "global\n\nbeta\n\nalpha\n\nproject")

    def test_recall_deduplicates_and_normalises(self):
        """Verify recall deduplicates workspace names and tolerates whitespace."""
        alpha_dir = self.manager.workspaces_root / "alpha"
        alpha_dir.mkdir(parents=True)
        (alpha_dir / "a.md").write_text("alpha", encoding="utf-8")

        output = self.manager.recall("  alpha , alpha ")
        self.assertEqual(output, "alpha")


class TestInstallInstructions(unittest.TestCase):
    def setUp(self):
        self.test_dir = Path(tempfile.mkdtemp())
        self.agents_file = self.test_dir / "AGENTS.md"

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_creates_file_with_fragment(self):
        changed, message = install_instructions(self.agents_file)
        self.assertTrue(changed)
        self.assertIn("Created", message)
        content = self.agents_file.read_text(encoding="utf-8")
        self.assertTrue(content.startswith(PIN_START_MARKER))
        self.assertTrue(content.rstrip().endswith(PIN_STOP_MARKER))

    def test_workspace_binding_written(self):
        install_instructions(self.agents_file, workspaces=["my-workspace"])
        content = self.agents_file.read_text(encoding="utf-8")
        self.assertIn("The Pin workspace for this project is `my-workspace`.", content)

    def test_appends_to_existing_content(self):
        self.agents_file.write_text("# Project\n\nRules.", encoding="utf-8")
        changed, message = install_instructions(self.agents_file)
        self.assertTrue(changed)
        self.assertIn("Added", message)
        content = self.agents_file.read_text(encoding="utf-8")
        self.assertTrue(content.startswith("# Project\n\nRules.\n"))
        self.assertIn(PIN_START_MARKER, content)

    def test_rerun_is_idempotent(self):
        install_instructions(self.agents_file, workspaces=["first"])
        changed, message = install_instructions(self.agents_file, workspaces=["first"])
        self.assertFalse(changed)
        self.assertIn("already contains", message)

    def test_rerun_with_new_workspace_rebinds(self):
        install_instructions(self.agents_file, workspaces=["first"])
        changed, message = install_instructions(self.agents_file, workspaces=["second"])
        self.assertTrue(changed)
        self.assertIn("Updated", message)
        content = self.agents_file.read_text(encoding="utf-8")
        self.assertEqual(content.count(PIN_START_MARKER), 1)
        self.assertIn("`second`", content)
        self.assertNotIn("`first`", content)

    def test_rerun_without_workspace_clears_binding(self):
        install_instructions(self.agents_file, workspaces=["first"])
        install_instructions(self.agents_file)
        content = self.agents_file.read_text(encoding="utf-8")
        self.assertNotIn("The Pin workspace for this project", content)

    def test_fragment_between_surrounding_text_preserved(self):
        before = "# Project\n\nIntro.\n\n"
        after = "\n## Later notes\n\nKeep me.\n"
        install_instructions(self.agents_file, workspaces=["first"])
        original = self.agents_file.read_text(encoding="utf-8")
        self.agents_file.write_text(before + original + after, encoding="utf-8")
        install_instructions(self.agents_file, workspaces=["second"])
        content = self.agents_file.read_text(encoding="utf-8")
        self.assertTrue(content.startswith(before))
        self.assertTrue(content.endswith(after.lstrip("\n")) or after in content)
        self.assertIn("`second`", content)
        self.assertEqual(content.count(PIN_START_MARKER), 1)

    def test_multiple_workspace_binding_written(self):
        install_instructions(self.agents_file, workspaces=["team-a", "team-b"])
        content = self.agents_file.read_text(encoding="utf-8")
        self.assertIn(
            "The Pin workspaces for this project are `team-a`, `team-b`.", content
        )

    def test_build_fragment_plural(self):
        fragment = build_fragment(["alpha", "beta"])
        self.assertIn(
            "The Pin workspaces for this project are `alpha`, `beta`.", fragment
        )

    def test_build_fragment_singular(self):
        fragment = build_fragment(["alpha"])
        self.assertIn("The Pin workspace for this project is `alpha`.", fragment)

    def test_build_fragment_empty(self):
        fragment = build_fragment(None)
        self.assertNotIn("The Pin workspace", fragment)

    def test_build_fragment_markers(self):
        fragment = build_fragment()
        self.assertEqual(
            fragment, f"{PIN_START_MARKER}\n{_instructions()}\n{PIN_STOP_MARKER}\n"
        )

    def test_upsert_preserves_missing_trailing_newline(self):
        content = "# Project\n\nRules."
        updated = upsert_fragment(content, build_fragment())
        self.assertTrue(updated.startswith("# Project\n\nRules.\n\n"))


class TestCLI(unittest.TestCase):
    def test_version_option(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["--version"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("pin-memory, version", result.output)

    def test_install_accepts_multiple_workspaces(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            result = runner.invoke(cli, ["install", "-w", "alpha", "-w", "beta"])
            self.assertEqual(result.exit_code, 0)
            content = Path("AGENTS.md").read_text(encoding="utf-8")
            self.assertIn(
                "The Pin workspaces for this project are `alpha`, `beta`.", content
            )

    def test_install_rejects_invalid_workspace(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            result = runner.invoke(cli, ["install", "-w", "a/b"])
            self.assertNotEqual(result.exit_code, 0)

    def test_install_rejects_empty_workspace(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            result = runner.invoke(cli, ["install", "-w", ""])
            self.assertNotEqual(result.exit_code, 0)


def _instructions() -> str:
    from pin_memory.server import PIN_INSTRUCTIONS

    return PIN_INSTRUCTIONS


if __name__ == "__main__":
    unittest.main()
