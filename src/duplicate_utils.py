import json
from pathlib import Path
from typing import Any

from internal.constants import OUTPUT_FOLDER_NAME


def load_all_guild_members() -> dict[str, dict[str, dict[str, Any]]]:
    guilds: dict[str, dict[str, dict[str, Any]]] = {}
    for members_file in Path(OUTPUT_FOLDER_NAME).glob("*/members.json"):
        guild_name = members_file.parent.name
        with members_file.open(encoding="utf-8") as f:
            guilds[guild_name] = json.load(f)
    return guilds


def find_cross_guild_duplicates() -> dict[str, list[str]]:
    guilds = load_all_guild_members()
    member_to_guilds: dict[str, list[str]] = {}

    for guild_name, members in guilds.items():
        for member_id in members:
            member_to_guilds.setdefault(member_id, []).append(guild_name)

    return {
        member_id: sorted(guilds_list)
        for member_id, guilds_list in member_to_guilds.items()
        if len(guilds_list) > 1
    }


def find_duplicate_names() -> dict[str, list[dict[str, str]]]:
    guilds = load_all_guild_members()
    name_to_members: dict[str, list[dict[str, str]]] = {}

    for guild_name, members in guilds.items():
        for member_id, data in members.items():
            name = (data.get("name") or data.get("global_name") or "").lower()
            if name:
                name_to_members.setdefault(name, []).append(
                    {"id": member_id, "guild": guild_name},
                )

    return {
        name: entries for name, entries in name_to_members.items() if len(entries) > 1
    }


def export_duplicates_to_json(
    output_fname: str = "",
) -> dict[str, Any]:
    if not output_fname:
        output_fname = f"{OUTPUT_FOLDER_NAME}/duplicates.json"

    result = {
        "cross_guild_members": find_cross_guild_duplicates(),
        "duplicate_names": find_duplicate_names(),
    }

    Path(output_fname).parent.mkdir(parents=True, exist_ok=True)
    with Path(output_fname).open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    return result


def display_duplicates() -> None:
    cross_guild = find_cross_guild_duplicates()
    if cross_guild:
        print(f"=== {len(cross_guild)} members found in multiple guilds ===")
        for member_id, guilds in sorted(cross_guild.items(), key=lambda x: int(x[0])):
            print(f"  {member_id}: {', '.join(guilds)}")
    else:
        print("No cross-guild duplicates found.")

    dup_names = find_duplicate_names()
    if dup_names:
        print(f"\n=== {len(dup_names)} duplicate names found ===")
        for name, entries in sorted(dup_names.items()):
            ids = ", ".join(f"{e['id']} ({e['guild']})" for e in entries)
            print(f"  '{name}': {ids}")
    else:
        print("No duplicate names found.")


if __name__ == "__main__":
    display_duplicates()
