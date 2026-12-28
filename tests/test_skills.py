from pathlib import Path

import pytest

from vdb_agent_kit.skills import lint, lint_tree, load, parse_frontmatter

ROOT = Path(__file__).resolve().parents[1] / "skills"
EXPECTED = {
    "vdb-mariadb-sizing",
    "vdb-mariadb-connect",
    "vdb-mariadb-ha-backup",
    "vdb-mariadb-version-compat",
}


def test_repo_skills_present() -> None:
    assert {p.name for p in ROOT.iterdir() if p.is_dir()} == EXPECTED


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_repo_skill_is_valid(name: str) -> None:
    assert lint(load(ROOT / name / "SKILL.md")) == []


def test_tree_is_valid() -> None:
    assert all(not problems for problems in lint_tree(ROOT).values())


def write(tmp_path: Path, folder: str, text: str) -> Path:
    d = tmp_path / folder
    d.mkdir()
    (d / "SKILL.md").write_text(text)
    return d / "SKILL.md"


def test_name_must_match_folder(tmp_path: Path) -> None:
    p = write(tmp_path, "x-skill", "---\nname: other\ndescription: d\n---\nbody\n")
    assert any("folder" in e for e in lint(load(p)))


def test_price_is_rejected(tmp_path: Path) -> None:
    p = write(tmp_path, "s", "---\nname: s\ndescription: d\n---\nCosts 500.000 VND\n")
    assert any("price" in e for e in lint(load(p)))


def test_vector_needs_notice(tmp_path: Path) -> None:
    p = write(tmp_path, "s", "---\nname: s\ndescription: d\n---\nUse VEC_DISTANCE_COSINE\n")
    assert any("Vector" in e for e in lint(load(p)))


def test_missing_frontmatter() -> None:
    with pytest.raises(ValueError):
        parse_frontmatter("# no frontmatter")


def test_missing_skill_file(tmp_path: Path) -> None:
    (tmp_path / "empty").mkdir()
    assert lint_tree(tmp_path) == {tmp_path / "empty" / "SKILL.md": ["missing SKILL.md"]}
