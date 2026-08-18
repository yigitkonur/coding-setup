#!/usr/bin/env python3
"""Behavioural tests for the installer, each against a throwaway HOME."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
EXPECTED_SKILLS = 80


class Base(unittest.TestCase):
    def script(self, name: str, *args: str, expect_ok: bool = True):
        result = subprocess.run(
            [PYTHON, str(REPO / "scripts" / name), *args],
            cwd=REPO, capture_output=True, text=True,
        )
        if expect_ok and result.returncode:
            self.fail(f"{name} failed\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}")
        return result

    def setup(self, home: Path, *args: str, **kw):
        return self.script("setup", "--home", str(home), "--yes", *args, **kw)


class ManifestTest(Base):
    def test_manifest_matches_shipped_skills(self) -> None:
        manifest = json.loads((REPO / "manifests" / "skills.lock.json").read_text())
        self.assertEqual(manifest["skill_count"], EXPECTED_SKILLS)
        self.assertEqual(len(list((REPO / "skills").iterdir())), EXPECTED_SKILLS)

    def test_company_private_skill_is_not_published(self) -> None:
        manifest = json.loads((REPO / "manifests" / "skills.lock.json").read_text())
        self.assertNotIn("zeo-image-finder", manifest["skills"])
        self.assertFalse((REPO / "skills" / "zeo-image-finder").exists())

    def test_every_skill_has_attribution(self) -> None:
        manifest = json.loads((REPO / "manifests" / "skills.lock.json").read_text())
        for name, item in manifest["skills"].items():
            self.assertTrue(item["source"].get("author"), f"{name} has no author")


class InstallTest(Base):
    def test_installs_every_agent_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            self.setup(home, "--all")
            self.script("validate", "--home", str(home))

            canonical = home / ".agents" / "skills"
            self.assertEqual(len(list(canonical.iterdir())), EXPECTED_SKILLS)

            links = sorted((home / ".claude" / "skills").iterdir())
            self.assertEqual(len(links), EXPECTED_SKILLS)
            for link in links:
                self.assertTrue(link.is_symlink(), f"{link} is not a symlink")
                self.assertTrue((link / "SKILL.md").is_file(), f"{link} does not resolve")

            for relative in (
                ".codex/AGENTS.md", ".claude/CLAUDE.md",
                ".factory/AGENTS.md", ".gemini/GEMINI.md", "MISSION_PROTOCOL.md",
            ):
                self.assertTrue((home / relative).is_file(), f"missing {relative}")

            registry = json.loads((home / ".gemini" / "config" / "skills.json").read_text())
            # The installer resolves HOME, so on macOS this is /private/var/...
            self.assertIn({"path": str(canonical.resolve())}, registry["entries"])

            again = self.setup(home, "--all")
            self.assertIn("Already current", again.stdout)

    def test_codex_only_never_touches_other_agents(self) -> None:
        """The 'independent from Claude' guarantee, stated as an assertion."""
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            self.setup(home, "--only", "codex")
            self.script("validate", "--home", str(home))

            self.assertEqual(len(list((home / ".agents" / "skills").iterdir())), EXPECTED_SKILLS)
            self.assertTrue((home / ".codex" / "AGENTS.md").is_file())
            for foreign in (".claude", ".factory", ".gemini"):
                self.assertFalse((home / foreign).exists(), f"{foreign} must not be created")

    def test_droid_only_gets_skills_with_no_mirror(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            self.setup(home, "--only", "droid")
            self.assertEqual(len(list((home / ".agents" / "skills").iterdir())), EXPECTED_SKILLS)
            self.assertTrue((home / ".factory" / "AGENTS.md").is_file())
            self.assertFalse((home / ".claude").exists())

    def test_gemini_file_is_contract_plus_overlay(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            self.setup(home, "--only", "gemini")
            contract = (REPO / "instructions" / "AGENTS.md").read_bytes()
            overlay = (REPO / "instructions" / "gemini.extra.md").read_bytes()
            self.assertEqual((home / ".gemini" / "GEMINI.md").read_bytes(), contract + overlay)
            # Droid takes the contract verbatim, so the copies cannot drift.
            # (Codex is the one agent that rewrites the prefix — see RegressionTest.)
            self.setup(home, "--only", "droid")
            self.assertEqual((home / ".factory" / "AGENTS.md").read_bytes(), contract)

    def test_no_skills_installs_instructions_only(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            self.setup(home, "--only", "codex", "--no-skills")
            self.assertTrue((home / ".codex" / "AGENTS.md").is_file())
            self.assertEqual(list((home / ".agents" / "skills").iterdir()), [])

    def test_unknown_agent_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            result = self.setup(Path(raw), "--only", "emacs", expect_ok=False)
            self.assertEqual(result.returncode, 2)
            self.assertIn("unknown agent", result.stderr)


class RegressionTest(Base):
    """Two bugs found by running the installer against a real, already-set-up HOME."""

    def test_codex_names_skills_with_dollar_others_with_slash(self) -> None:
        """Codex's prompt says skills are named `$SkillName`; the rest use /name."""
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            self.setup(home, "--all")
            codex = (home / ".codex" / "AGENTS.md").read_text()
            self.assertIn("`$brainstorming`", codex)
            self.assertNotIn("`/brainstorming`", codex)
            for relative in (".claude/CLAUDE.md", ".factory/AGENTS.md", ".gemini/GEMINI.md"):
                text = (home / relative).read_text()
                self.assertIn("`/brainstorming`", text, relative)
                self.assertNotIn("`$brainstorming`", text, relative)

    def make_plugin_skill(self, home: Path) -> Path:
        plugin = home / "plugin" / "skills" / "tdd"
        plugin.mkdir(parents=True)
        (plugin / "SKILL.md").write_text("---\nname: tdd\ndescription: from the plugin\n---\n")
        canonical = home / ".agents" / "skills"
        canonical.mkdir(parents=True)
        (canonical / "tdd").symlink_to(plugin)
        return canonical

    def test_skill_symlinked_elsewhere_is_left_alone(self) -> None:
        """A skill linked to a plugin is owned by that plugin; do not freeze a copy."""
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            canonical = self.make_plugin_skill(home)
            result = self.setup(home, "--only", "claude")
            self.assertTrue((canonical / "tdd").is_symlink(), "the plugin link was clobbered")
            self.assertIn("from the plugin", (canonical / "tdd" / "SKILL.md").read_text())
            self.assertIn("Left 1 skill", result.stdout)
            # Claude still reaches it, through the canonical root.
            link = home / ".claude" / "skills" / "tdd"
            self.assertTrue(link.is_symlink())
            self.assertIn("from the plugin", (link / "SKILL.md").read_text())
            # And validate accepts a HOME that owns a skill this way.
            self.script("validate", "--home", str(home))

    def test_replace_links_overrides_deliberately(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            canonical = self.make_plugin_skill(home)
            self.setup(home, "--only", "codex", "--replace-links")
            self.assertFalse((canonical / "tdd").is_symlink())
            self.assertNotIn("from the plugin", (canonical / "tdd" / "SKILL.md").read_text())


class SafetyTest(Base):
    def test_dry_run_creates_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw) / "not-created"
            result = self.setup(home, "--all", "--dry-run")
            self.assertIn("DRY-RUN complete", result.stdout)
            self.assertFalse(home.exists())

    def test_preserves_foreign_entries_and_restores(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            prior = home / ".codex" / "AGENTS.md"
            prior.parent.mkdir(parents=True)
            prior.write_text("my own instructions\n")

            registry = home / ".gemini" / "config" / "skills.json"
            registry.parent.mkdir(parents=True)
            registry.write_text(json.dumps({"entries": [{"path": "/opt/other"}], "keep": True}))

            external = home / "my-skill"
            external.mkdir()
            (external / "SKILL.md").write_text("---\nname: mine\ndescription: mine\n---\n")
            foreign_link = home / ".claude" / "skills" / "mine"
            foreign_link.parent.mkdir(parents=True)
            foreign_link.symlink_to(external)

            self.setup(home, "--all")
            self.script("validate", "--home", str(home))

            # Someone else's registry entry and skill link both survive.
            installed = json.loads(registry.read_text())
            self.assertTrue(installed["keep"])
            self.assertIn({"path": "/opt/other"}, installed["entries"])
            self.assertTrue(foreign_link.is_symlink())

            backups = sorted((home / ".coding-setup" / "backups").glob("*/backup.json"))
            self.assertEqual(len(backups), 1)
            self.script("restore", "--home", str(home), str(backups[0].parent))
            self.assertEqual(prior.read_text(), "my own instructions\n")
            self.assertFalse((home / ".agents" / "skills" / "tdd").exists())
            self.assertTrue(foreign_link.is_symlink())

    def test_refuses_to_shadow_a_real_directory(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            collision = home / ".claude" / "skills" / "tdd"
            collision.mkdir(parents=True)
            (collision / "SKILL.md").write_text("---\nname: tdd\ndescription: mine\n---\n")
            result = self.setup(home, "--only", "claude", expect_ok=False)
            self.assertEqual(result.returncode, 1)
            self.assertIn("collision", result.stderr)
            self.assertTrue((collision / "SKILL.md").is_file())


class BootstrapTest(Base):
    def test_bootstrap_delegates_to_a_local_checkout(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            home = Path(raw)
            result = subprocess.run(
                ["sh", str(REPO / "install.sh"), "--home", str(home), "--yes",
                 "--only", "codex", "--dry-run"],
                cwd=REPO, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("DRY-RUN complete", result.stdout)
            # No network: a local checkout must be used as-is.
            self.assertNotIn("cloning", result.stdout)

    def test_cli_commands_are_known_and_official(self) -> None:
        expected = {
            "codex": ("brew install --cask codex", "npm install -g @openai/codex"),
            "claude": ("curl -fsSL https://claude.ai/install.sh | bash",),
            "droid": ("curl -fsSL https://app.factory.ai/cli | sh",),
            "gemini": ("curl -fsSL https://antigravity.google/cli/install.sh | bash",),
        }
        for agent, allowed in expected.items():
            out = subprocess.run(
                ["sh", str(REPO / "scripts" / "clis.sh"), "command", agent],
                capture_output=True, text=True, check=True,
            ).stdout.strip()
            self.assertIn(out, allowed, f"{agent} resolved to an unexpected command: {out}")


if __name__ == "__main__":
    unittest.main()
