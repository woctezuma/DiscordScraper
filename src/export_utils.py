import csv
import json
from pathlib import Path
from typing import Any

from internal.constants import OUTPUT_FOLDER_NAME
from src.load_aggregate_from_disk import load_aggregate_from_disk

EXPORT_FORMATS = ["json", "csv", "txt"]


def _get_output_path(output_fname: str, default_fname: str) -> Path:
    output_path = Path(output_fname or f"{OUTPUT_FOLDER_NAME}/{default_fname}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    return output_path


def export_to_json(
    data: dict[str, dict[str, Any]],
    output_fname: str = "",
) -> None:
    output_path = _get_output_path(output_fname, "profiles.json")
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, sort_keys=True)


def _flatten_value(value: object) -> str:
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value) if value is not None else ""


def export_to_csv(
    data: dict[str, dict[str, Any]],
    output_fname: str = "",
) -> None:
    if not data:
        return

    output_path = _get_output_path(output_fname, "profiles.csv")
    all_keys: set[str] = set()
    for profile in data.values():
        all_keys.update(profile.keys())
    fieldnames = sorted(all_keys)

    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for _member_id, profile in sorted(data.items(), key=lambda x: int(x[0])):
            row = {k: _flatten_value(profile.get(k)) for k in fieldnames}
            writer.writerow(row)


def export_to_txt(
    data: dict[str, dict[str, Any]],
    output_fname: str = "",
) -> None:
    output_path = _get_output_path(output_fname, "profiles.txt")
    lines = []
    for member_id, profile in sorted(data.items(), key=lambda x: int(x[0])):
        lines.append(f"=== Member ID: {member_id} ===")
        for key, val in sorted(profile.items()):
            lines.append(f"  {key}: {_flatten_value(val)}")
        lines.append("")
    with output_path.open("w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def export_profiles(
    fmt: str = "json",
    output_fname: str = "",
) -> None:
    data = load_aggregate_from_disk()
    if fmt == "json":
        export_to_json(data, output_fname)
    elif fmt == "csv":
        export_to_csv(data, output_fname)
    elif fmt == "txt":
        export_to_txt(data, output_fname)
    else:
        msg = f"Unsupported format: {fmt}. Supported: {EXPORT_FORMATS}"
        raise ValueError(msg)


if __name__ == "__main__":
    export_profiles("json")
