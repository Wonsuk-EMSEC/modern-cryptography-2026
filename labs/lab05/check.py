"""Dispatch Lab05 feedback to the selected Part's own checker."""
from __future__ import annotations
import argparse
from importlib import import_module
from pathlib import Path
from .common import DEFAULT_WORKSPACE, GpgError
from .student import load_implementation


def check_part(number: int, implementation, workspace: Path) -> dict:
    if number not in range(1, 9):
        raise ValueError("Part must be between 1 and 8")
    module = import_module(f"labs.lab05.part{number:02d}.tests.check")
    return module.check(implementation, workspace)


def run_cli(part: int | None = None, *, checker=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    if part is None:
        parser.add_argument("--part", type=int, choices=range(1, 9), required=True)
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE)
    args = parser.parse_args()
    number = args.part if part is None else part
    try:
        implementation = load_implementation()
        result = (check_part(number, implementation, args.workspace) if checker is None
                  else checker(implementation, args.workspace))
    except NotImplementedError as error:
        parser.exit(1, f"Part {number:02d}: TODO — {error}\n")
    except (AssertionError, GpgError, RuntimeError, OSError, ValueError) as error:
        parser.exit(1, f"Part {number:02d}: FAIL — {error}\n")
    print(f"Part {number:02d}: PASS")
    for name, value in result.items():
        print(f"  {name}: {value}")
    return 0


def main() -> int:
    return run_cli()


if __name__ == "__main__":
    raise SystemExit(main())
