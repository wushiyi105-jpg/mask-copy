from typer.testing import CliRunner

import mask_copy.__main__ as cli


def test_sample_command(monkeypatch):
    monkeypatch.setattr(cli, "execute", lambda fields: {"result": {"summary": "sample-ok", "sections": []}})
    result = CliRunner().invoke(cli.app, ["sample"])
    assert result.exit_code == 0
    assert "sample-ok" in result.stdout


def test_legacy_demo_command_still_works(monkeypatch):
    monkeypatch.setattr(cli, "execute", lambda fields: {"result": {"summary": "demo-compatible", "sections": []}})
    result = CliRunner().invoke(cli.app, ["demo"])
    assert result.exit_code == 0
    assert "demo-compatible" in result.stdout
