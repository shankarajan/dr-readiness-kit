"""Usage: python -m dr_check inventory.json [--today YYYY-MM-DD]"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .checks import InventoryError, check, recovery_order


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dr_check", description="Check DR readiness.")
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    args = parser.parse_args(argv)
    try:
        inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
        order = recovery_order(inventory)
        findings = check(inventory, args.today)
    except KeyError as error:
        print(f"error: missing field {error}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print("Recovery order: " + " > ".join(order))
    print(f"Findings: {len(findings)}")
    for item in findings:
        print(f"  {item.service}: {item.message}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
