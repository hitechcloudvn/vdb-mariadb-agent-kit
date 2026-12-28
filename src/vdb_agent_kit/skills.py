"""Lint Agent Skills (``skills/<name>/SKILL.md``) in this repository.

Rules follow the Agent Skills format: YAML frontmatter with ``name`` (lowercase letters,
digits and hyphens, max 64 chars, equal to the folder name) and ``description``
(non-empty, max 1024 chars). We also enforce house rules: no prices in skills, and
any skill that mentions MariaDB Vector must say that vDB does not offer 11.8 yet.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PRICE_RE = re.compile(r"\d[\d.,]*\s*(?:VND|VNĐ|đ\b|USD|\$/|/tháng|per month)", re.IGNORECASE)
VECTOR_NOTICE = "MariaDB Vector needs 11.8"


@dataclass(frozen=True)
class Skill:
    path: Path
    meta: dict[str, str]
    body: str


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple ``key: value`` YAML frontmatter delimited by ``---`` lines."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing frontmatter (file must start with ---)")
    try:
        end = next(i for i, ln in enumerate(lines[1:], 1) if ln.strip() == "---")
    except StopIteration as exc:
        raise ValueError("unterminated frontmatter") from exc
    meta: dict[str, str] = {}
    for ln in lines[1:end]:
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        key, sep, value = ln.partition(":")
        if not sep or ln.startswith((" ", "\t")):
            raise ValueError(f"unsupported frontmatter line: {ln!r}")
        meta[key.strip()] = value.strip().strip("\"'")
    return meta, "\n".join(lines[end + 1 :])


def load(skill_md: Path) -> Skill:
    meta, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
    return Skill(path=skill_md, meta=meta, body=body)


def lint(skill: Skill) -> list[str]:
    """Return a list of problems for one skill (empty list = valid)."""
    problems: list[str] = []
    name = skill.meta.get("name", "")
    desc = skill.meta.get("description", "")
    folder = skill.path.parent.name
    if not NAME_RE.match(name) or len(name) > 64:
        problems.append(f"name {name!r} must be lowercase-hyphenated, <= 64 chars")
    if name != folder:
        problems.append(f"name {name!r} must equal folder name {folder!r}")
    if not desc or len(desc) > 1024:
        problems.append("description must be 1..1024 characters")
    if not skill.body.strip():
        problems.append("body is empty")
    if PRICE_RE.search(skill.body) or PRICE_RE.search(desc):
        problems.append("skills must not contain prices; link to the product page instead")
    if re.search(r"\bVECTOR\b|VEC_DISTANCE", skill.body) and VECTOR_NOTICE not in skill.body:
        problems.append(f"mentions MariaDB Vector without the notice {VECTOR_NOTICE!r}")
    return problems


def lint_tree(root: Path) -> dict[Path, list[str]]:
    """Lint every ``SKILL.md`` under ``root``; folders without one are reported too."""
    results: dict[Path, list[str]] = {}
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        skill_md = folder / "SKILL.md"
        if not skill_md.is_file():
            results[skill_md] = ["missing SKILL.md"]
            continue
        try:
            results[skill_md] = lint(load(skill_md))
        except ValueError as exc:
            results[skill_md] = [str(exc)]
    return results
