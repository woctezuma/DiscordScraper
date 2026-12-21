import sys

import export_profiles


def test_default_format_comes_from_config(monkeypatch) -> None:
    captured = {}
    monkeypatch.setattr(
        export_profiles,
        "get_account_settings",
        lambda: {"export_format": "csv"},
    )
    monkeypatch.setattr(sys, "argv", ["export_profiles.py"])
    monkeypatch.setattr(
        export_profiles,
        "export_profiles",
        lambda fmt: captured.setdefault("fmt", fmt),
    )

    export_profiles.main()

    assert captured["fmt"] == "csv"


def test_command_line_format_overrides_config(monkeypatch) -> None:
    captured = {}
    monkeypatch.setattr(sys, "argv", ["export_profiles.py", "txt"])
    monkeypatch.setattr(
        export_profiles,
        "export_profiles",
        lambda fmt: captured.setdefault("fmt", fmt),
    )

    export_profiles.main()

    assert captured["fmt"] == "txt"


def test_missing_config_falls_back_to_json(monkeypatch) -> None:
    def missing_config():
        raise FileNotFoundError

    monkeypatch.setattr(export_profiles, "get_account_settings", missing_config)

    assert export_profiles.get_default_format() == "json"
