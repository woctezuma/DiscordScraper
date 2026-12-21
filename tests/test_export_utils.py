import json
from pathlib import Path

import src.export_utils as export_utils
from src.export_utils import (
    export_to_csv,
    export_to_json,
    export_to_txt,
)


class TestExportToJson:
    def test_writes_json(self, tmp_path: Path) -> None:
        data = {"123": {"id": 123, "name": "test"}}
        output = tmp_path / "out.json"
        export_to_json(data, str(output))
        with output.open() as f:
            loaded = json.load(f)
        assert loaded == data


class TestExportToCsv:
    def test_writes_csv(self, tmp_path: Path) -> None:
        data = {
            "123": {"id": 123, "name": "Alice"},
            "456": {"id": 456, "name": "Bob", "bio": "hello"},
        }
        output = tmp_path / "out.csv"
        export_to_csv(data, str(output))
        content = output.read_text()
        assert "id" in content
        assert "Alice" in content
        assert "Bob" in content

    def test_empty_data(self, tmp_path: Path) -> None:
        output = tmp_path / "empty.csv"
        export_to_csv({}, str(output))
        assert not output.exists()


class TestExportToTxt:
    def test_writes_txt(self, tmp_path: Path) -> None:
        data = {"123": {"id": 123, "name": "test"}}
        output = tmp_path / "out.txt"
        export_to_txt(data, str(output))
        content = output.read_text()
        assert "123" in content
        assert "test" in content


class TestExportPaths:
    def test_default_exports_create_parent_directory(
        self,
        tmp_path: Path,
        monkeypatch,
    ) -> None:
        output_dir = tmp_path / "missing" / "DataScraped"
        monkeypatch.setattr(export_utils, "OUTPUT_FOLDER_NAME", str(output_dir))

        export_to_json({})
        export_to_csv({"123": {"id": 123}})
        export_to_txt({})

        assert (output_dir / "profiles.json").is_file()
        assert (output_dir / "profiles.csv").is_file()
        assert (output_dir / "profiles.txt").is_file()
