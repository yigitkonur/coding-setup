#!/usr/bin/env python3
"""Shared, dependency-free helpers for the agent-setup tools."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Iterable


IGNORED_PARTS = {".DS_Store", "__pycache__"}


def ignored(path: Path) -> bool:
    return any(part in IGNORED_PARTS for part in path.parts) or path.suffix == ".pyc"


def tree_entries(root: Path) -> Iterable[tuple[str, str, bytes]]:
    """Yield a stable representation of all files and symlinks in a tree."""
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        relative = path.relative_to(root)
        if ignored(relative):
            continue
        name = relative.as_posix()
        if path.is_symlink():
            yield ("link", name, os.readlink(path).encode())
        elif path.is_file():
            yield ("file", name, path.read_bytes())


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for kind, name, payload in tree_entries(root):
        digest.update(kind.encode() + b"\0")
        digest.update(name.encode() + b"\0")
        digest.update(str(len(payload)).encode() + b"\0")
        digest.update(payload)
        digest.update(b"\0")
    return digest.hexdigest()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def same_entry(left: Path, right: Path) -> bool:
    if left.is_symlink() or right.is_symlink():
        return left.is_symlink() and right.is_symlink() and os.readlink(left) == os.readlink(right)
    if left.is_dir() and right.is_dir():
        return tree_hash(left) == tree_hash(right)
    if left.is_file() and right.is_file():
        return file_hash(left) == file_hash(right)
    return False


def copy_entry(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.is_symlink():
        destination.symlink_to(os.readlink(source))
    elif source.is_dir():
        shutil.copytree(source, destination, symlinks=True)
    else:
        shutil.copy2(source, destination)


def entry_exists(path: Path) -> bool:
    return path.exists() or path.is_symlink()


def move_entry(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source), str(destination))


def write_json(path: Path, value: object, mode: int | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    if mode is not None:
        temporary.chmod(mode)
    temporary.replace(path)


def load_json(path: Path, default: object | None = None) -> object:
    if not path.exists():
        if default is None:
            raise FileNotFoundError(path)
        return default
    return json.loads(path.read_text())


def normalize_registry_path(raw: str, home: Path) -> Path:
    value = raw.replace("${HOME}", str(home)).replace("$HOME", str(home))
    if value == "~":
        value = str(home)
    elif value.startswith("~/"):
        value = str(home / value[2:])
    return Path(value).resolve(strict=False)


# --- Agent routing -----------------------------------------------------------
# The whole architecture. Skills live once at ~/.agents/skills; each agent is a
# thin adapter over that root. Discovery values are verified by live probe:
#   native   - the agent reads ~/.agents/skills itself; nothing to install
#   symlinks - one absolute symlink per skill under <home>/skills
#   registry - one JSON entry pointing at the canonical root

AGENTS = {
    "codex": {
        "label": "Codex",
        "cli": "codex",
        "home": ".codex",
        "instructions": ".codex/AGENTS.md",
        "discovery": "native",
        # Codex's own prompt: "If the user names an available skill (with
        # `$SkillName` or plain text)". The other three use /skill-name.
        "prefix": "$",
    },
    "claude": {
        "label": "Claude Code",
        "cli": "claude",
        "home": ".claude",
        "instructions": ".claude/CLAUDE.md",
        "discovery": "symlinks",
        "mirror": ".claude/skills",
    },
    "droid": {
        "label": "Factory Droid",
        "cli": "droid",
        "home": ".factory",
        "instructions": ".factory/AGENTS.md",
        "discovery": "native",
    },
    "gemini": {
        "label": "Antigravity (agy)",
        "cli": "agy",
        "home": ".gemini",
        "instructions": ".gemini/GEMINI.md",
        "discovery": "registry",
        "registry": ".gemini/config/skills.json",
    },
}

CANONICAL_SKILLS = ".agents/skills"
STATE_PATH = ".agents/.coding-setup-state.json"
BACKUP_ROOT = ".coding-setup"
MISSION_PROTOCOL = "MISSION_PROTOCOL.md"


def instruction_bytes(repo: Path, agent: str, skills: Iterable[str]) -> bytes:
    """The exact bytes installed for one agent.

    One contract file serves every agent, so the copies cannot drift. Two things
    are genuinely per-agent and are applied here rather than by forking the file:

      - the skill-invocation prefix (Codex names skills `$tdd`, the rest `/tdd`),
        rewritten only for known skill names so no unrelated text can be touched;
      - an optional instructions/<agent>.extra.md overlay, appended.
    """
    text = (repo / "instructions" / "AGENTS.md").read_text()
    prefix = AGENTS[agent].get("prefix", "/")
    if prefix != "/":
        for name in skills:
            text = text.replace(f"`/{name}`", f"`{prefix}{name}`")
    data = text.encode()
    extra = repo / "instructions" / f"{agent}.extra.md"
    if extra.is_file():
        data += extra.read_bytes()
    return data


def instruction_hash(repo: Path, agent: str, skills: Iterable[str]) -> str:
    return hashlib.sha256(instruction_bytes(repo, agent, skills)).hexdigest()


def links_outside(entry: Path, root: Path) -> bool:
    """True when `entry` is a symlink deliberately pointing somewhere else.

    A skill symlinked to a plugin or a dev checkout is a statement that another
    source of truth owns it. Overwriting that with a frozen copy silently breaks
    the user's updates, so the installer leaves it alone unless told otherwise.
    """
    if not entry.is_symlink():
        return False
    try:
        return root.resolve(strict=False) not in entry.resolve(strict=False).parents
    except OSError:
        return True


def detect(home: Path, agent: str) -> bool:
    """An agent counts as present if its CLI is on PATH or its home dir exists."""
    spec = AGENTS[agent]
    return shutil.which(spec["cli"]) is not None or (home / spec["home"]).is_dir()
