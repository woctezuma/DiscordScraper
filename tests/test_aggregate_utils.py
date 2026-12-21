import json
from pathlib import Path

import pytest

import src.aggregate_utils as aggregate_utils


def test_save_aggregate_creates_parent_directory(
    tmp_path: Path,
    monkeypatch,
) -> None:
    output_dir = tmp_path / "missing" / "DataScraped"
    monkeypatch.setattr(aggregate_utils, "OUTPUT_FOLDER_NAME", str(output_dir))
    data = {"123": {"id": 123, "name": "test"}}

    aggregate_utils.save_aggregate_to_disk(data)

    output_path = output_dir / "profiles.json"
    assert json.loads(output_path.read_text(encoding="utf-8")) == data
    assert list(output_dir.iterdir()) == [output_path]


def test_failed_aggregate_write_preserves_previous_file(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setattr(aggregate_utils, "OUTPUT_FOLDER_NAME", str(tmp_path))
    output_path = tmp_path / "profiles.json"
    aggregate_utils.save_aggregate_to_disk({"123": {"id": 123}})
    previous_content = output_path.read_text(encoding="utf-8")

    def fail_dump(*args, **kwargs) -> None:
        raise RuntimeError("write failed")

    monkeypatch.setattr(aggregate_utils.json, "dump", fail_dump)

    with pytest.raises(RuntimeError, match="write failed"):
        aggregate_utils.save_aggregate_to_disk({"456": {"id": 456}})

    assert output_path.read_text(encoding="utf-8") == previous_content
    assert list(tmp_path.iterdir()) == [output_path]
