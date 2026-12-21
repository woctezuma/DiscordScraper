import json
import tempfile
from pathlib import Path
from typing import Any

from internal.constants import (
    AGGREGATED_PROFILES_FNAME,
    OUTPUT_FOLDER_NAME,
)
from internal.utils import list_individual_profiles


def save_aggregate_to_disk(
    aggregate: dict[str, dict[str, Any]],
    output_fname: str = AGGREGATED_PROFILES_FNAME,
) -> None:
    output_path = Path(f"{OUTPUT_FOLDER_NAME}/{output_fname}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf8",
            dir=output_path.parent,
            prefix=f".{output_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as f:
            temporary_path = Path(f.name)
            json.dump(aggregate, f, indent=2, ensure_ascii=False)
        temporary_path.replace(output_path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def aggregate_profiles(output_fname: str = "") -> dict[str, dict[str, Any]]:
    d: dict[str, dict[str, Any]] = {}
    for fname in list_individual_profiles():
        with Path(fname).open(encoding="utf-8") as f:
            data = json.load(f)
            d[data["id"]] = data

    if output_fname:
        save_aggregate_to_disk(d, output_fname)

    return d
