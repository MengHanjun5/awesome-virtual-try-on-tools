#!/usr/bin/env python3
"""Validate the tool dataset and report every invalid entry."""

import argparse
import sys
from pathlib import Path

from tool_data import DATA_PATH, load_tools


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_PATH, help="path to the tool dataset")
    args = parser.parse_args()
    try:
        tools = load_tools(args.data)
    except ValueError as error:
        print(f"Data validation failed:\n{error}", file=sys.stderr)
        return 1

    third_party = sum(not tool["maintainer_owned"] for tool in tools)
    print(f"Validated {len(tools)} tools ({third_party} third-party).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
