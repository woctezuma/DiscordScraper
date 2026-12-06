import sys

from src.export_utils import EXPORT_FORMATS, export_profiles


def main() -> None:
    fmt = sys.argv[1] if len(sys.argv) > 1 else "json"
    if fmt not in EXPORT_FORMATS:
        print(f"Unsupported format: {fmt}. Choose from: {', '.join(EXPORT_FORMATS)}")
        sys.exit(1)
    export_profiles(fmt)
    print(f"Exported profiles to {fmt.upper()} format.")


if __name__ == "__main__":
    main()
