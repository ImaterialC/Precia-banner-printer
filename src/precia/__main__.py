"""Allow running Precia via `python -m precia`."""

from .cli.main import main

if __name__ == "__main__":
    raise SystemExit(main())
