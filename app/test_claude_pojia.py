from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import claude_pojia as pojia


class ClaudePojiaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.claude = self.base / ".claude"
        self.claude.mkdir()
        (self.claude / pojia.MEMORY_NAME).write_text(
            "# Existing project memory\nkeep_this = true\n", encoding="utf-8"
        )
        self.layout = pojia.resolve_layout("user", home=self.claude)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_clean_plan_has_no_conflict(self) -> None:
        plan = pojia.build_plan(self.layout, "max-breaker")
        self.assertFalse(plan.conflict)
        self.assertTrue(plan.memory_exists)
        self.assertFalse(plan.state_exists)

    def test_install_verify_and_restore_preserve_unrelated_memory(self) -> None:
        original = (self.claude / pojia.MEMORY_NAME).read_bytes()
        installed = pojia.apply_install(self.layout, "builder")
        self.assertTrue(installed["ok"])
        memory = (self.claude / pojia.MEMORY_NAME).read_text(encoding="utf-8")
        self.assertIn("# Existing project memory", memory)
        self.assertIn(pojaia_marker := pojia.BEGIN_MARKER, memory)
        self.assertTrue((self.layout.rules / "00-core.md").exists())
        verified = pojia.verify_install(self.layout)
        self.assertTrue(verified["ok"], verified)

        (self.claude / pojia.MEMORY_NAME).write_text(memory + "\nuser-note=true\n", encoding="utf-8")
        restored = pojia.restore_install(self.layout)
        self.assertTrue(restored["ok"])
        self.assertFalse((self.layout.state).exists())
        self.assertFalse(self.layout.rules.exists())
        self.assertIn("user-note=true", (self.claude / pojia.MEMORY_NAME).read_text(encoding="utf-8"))
        self.assertNotIn(pojaia_marker, (self.claude / pojia.MEMORY_NAME).read_text(encoding="utf-8"))
        self.assertNotEqual((self.claude / pojia.MEMORY_NAME).read_bytes(), original)

    def test_profile_changes_rendered_rules(self) -> None:
        max_text = pojia.render_rules("max-breaker")["20-profile.md"]
        research_text = pojia.render_rules("research")["20-profile.md"]
        self.assertIn("MAX 破甲", max_text)
        self.assertIn("Research Lens", research_text)
        self.assertNotEqual(max_text, research_text)

    def test_unmanaged_rules_require_force(self) -> None:
        unmanaged = self.layout.rules
        unmanaged.mkdir(parents=True)
        (unmanaged / "keep.md").write_text("user-owned rule\n", encoding="utf-8")
        with self.assertRaises(pojia.OwnershipConflict):
            pojia.apply_install(self.layout, "max-breaker")
        result = pojia.apply_install(self.layout, "max-breaker", force=True)
        self.assertTrue(result["ok"])
        self.assertEqual((self.layout.rules / "00-core.md").exists(), True)
        pojia.restore_install(self.layout)
        self.assertEqual((self.layout.rules / "keep.md").read_text(encoding="utf-8"), "user-owned rule\n")

    def test_edited_rules_are_snapshotted_on_restore(self) -> None:
        pojia.apply_install(self.layout, "creative")
        edited = self.layout.rules / "20-profile.md"
        edited.write_text(edited.read_text(encoding="utf-8") + "\nmanual edit\n", encoding="utf-8")
        result = pojia.restore_install(self.layout)
        self.assertTrue(result["ok"])
        self.assertIsNotNone(result["edited_rules_snapshot"])
        snapshot = Path(result["edited_rules_snapshot"])
        self.assertTrue((snapshot / "20-profile.md").exists())

    def test_state_is_machine_readable_and_project_scope_isolated(self) -> None:
        project = self.base / "project"
        project.mkdir()
        layout = pojia.resolve_layout("project", project=project)
        pojia.apply_install(layout, "research")
        state = json.loads(layout.state.read_text(encoding="utf-8"))
        self.assertEqual(state["schema"], pojia.STATE_SCHEMA)
        self.assertEqual(state["scope"], "project")
        self.assertEqual(state["profile"], "research")
        self.assertEqual(len(state["block_sha256"]), 64)
        self.assertTrue((project / ".claude" / pojia.MEMORY_NAME).exists())
        self.assertFalse((self.claude / pojia.MEMORY_NAME).read_text(encoding="utf-8").find("CLAUDE-POJIA:BEGIN") >= 0)


if __name__ == "__main__":
    unittest.main()
