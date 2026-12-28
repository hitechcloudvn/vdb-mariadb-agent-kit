import pytest

from vdb_agent_kit.cli import main


def test_grants_reads_password_from_env(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("VDB_AGENT_PASSWORD", "s3cret")
    assert main(["grants", "--role", "readonly", "--db", "shop"]) == 0
    out = capsys.readouterr().out
    assert "'mcp_ro_shop'@'%' IDENTIFIED BY 's3cret'" in out
    assert "GRANT SELECT, SHOW VIEW ON `shop`.*" in out


def test_grants_requires_password(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("VDB_AGENT_PASSWORD", raising=False)
    with pytest.raises(SystemExit):
        main(["grants", "--role", "readonly", "--db", "shop"])


def test_generate_password_goes_to_stderr(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("VDB_AGENT_PASSWORD", raising=False)
    assert main(["grants", "--role", "migrator", "--db", "shop", "--generate-password"]) == 0
    captured = capsys.readouterr()
    assert "generated password" in captured.err
    assert "MAX_USER_CONNECTIONS 2" in captured.out


def test_overrides(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setenv("VDB_AGENT_PASSWORD", "x")
    main(
        [
            "grants",
            "--role",
            "explain",
            "--db",
            "shop",
            "--user",
            "agent1",
            "--host",
            "10.0.0.%",
            "--max-connections",
            "3",
            "--max-statement-time",
            "0",
            "--no-global",
        ]
    )
    out = capsys.readouterr().out
    assert "'agent1'@'10.0.0.%'" in out
    assert "MAX_USER_CONNECTIONS 3;" in out
    assert "GRANT PROCESS" not in out


def test_revoke(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["grants", "--role", "readonly", "--db", "shop", "--revoke"]) == 0
    assert capsys.readouterr().out == "DROP USER IF EXISTS 'mcp_ro_shop'@'%';\n"


def test_invalid_db_returns_2(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VDB_AGENT_PASSWORD", "x")
    assert main(["grants", "--role", "readonly", "--db", "bad name"]) == 2


def test_lint_skills_ok(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["lint-skills", "skills"]) == 0
    assert "4 skills OK" in capsys.readouterr().out


def test_roles(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["roles"]) == 0
    assert "migrator" in capsys.readouterr().out
