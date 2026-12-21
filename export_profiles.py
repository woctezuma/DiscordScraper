import sys

from internal.utils import get_account_settings
from src.export_utils import EXPORT_FORMATS, export_profiles


def get_default_format() -> str:
    try:
        return get_account_settings().get("export_format", "json")
    except FileNotFoundError:
        return "json"


def main() -> None:
    fmt = sys.argv[1] if len(sys.argv) > 1 else get_default_format()
    if fmt not in EXPORT_FORMATS:
        print(f"Unsupported format: {fmt}. Choose from: {', '.join(EXPORT_FORMATS)}")
        sys.exit(1)
    export_profiles(fmt)
    print(f"Exported profiles to {fmt.upper()} format.")


if __name__ == "__main__":
    main()
