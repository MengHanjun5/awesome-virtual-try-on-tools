#!/usr/bin/env python3
"""Render the tool list inside the README's generated markers."""

import argparse
import re
import sys
import tempfile
from pathlib import Path

from tool_data import CATEGORIES, PRICING, ROOT, load_tools


README = ROOT / "README.md"
START = re.compile(r"^<!-- BEGIN GENERATED TOOLS -->(\r?\n|$)", re.MULTILINE)
END = re.compile(r"^<!-- END GENERATED TOOLS -->\r?$", re.MULTILINE)
REGISTRATION = {True: "Required", False: "Optional", "unknown": "Unknown"}
TRY_ON_TYPES = {
    "clothes": "Clothing",
    "glasses": "Eyewear",
    "jewelry": "Jewelry",
    "hair": "Hair",
    "makeup": "Makeup",
    "all-in-one": "Multiple categories",
}


def escape_cell(value):
    return re.sub(r"([\\|`*_\[\]<>~])", r"\\\1", value)


def render(tools):
    dates = [tool["last_verified"] for tool in tools if tool["last_verified"]]
    lines = [f"Last Updated: {max(dates, default='Unknown')}", ""]
    ordered = sorted(tools, key=lambda tool: (tool["name"].casefold(), tool["id"]))

    for category, heading in CATEGORIES.items():
        lines.extend([
            f"## {heading}",
            "",
            "| Tool | Description | Try-On Type | Pricing | Registration | Website |",
            "| --- | --- | --- | --- | --- | --- |",
        ])
        for tool in ordered:
            if tool["categories"][0] != category:
                continue
            types = [TRY_ON_TYPES[item] for item in tool["categories"] if item != "all-in-one"]
            fields = (
                escape_cell(tool["name"]),
                escape_cell(tool["description"]),
                ", ".join(types) or TRY_ON_TYPES[category],
                PRICING[tool["pricing"]],
                REGISTRATION[tool["requires_login"]],
                f"[Official tool](<{tool['url']}>)",
            )
            lines.append("| " + " | ".join(fields) + " |")
        lines.append("")
    return "\n".join(lines).rstrip("\n")


def update_region(original, tools):
    starts, ends = list(START.finditer(original)), list(END.finditer(original))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() > ends[0].start():
        raise ValueError("README must contain one ordered pair of generated list markers")
    start, end = starts[0], ends[0]
    newline = start.group(1)
    content = render(tools).replace("\n", newline)
    return original[:start.end()] + newline + content + newline * 2 + original[end.start():]


def write_readme(updated):
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=README.parent, delete=False) as handle:
            temp_path = Path(handle.name)
            handle.write(updated.encode("utf-8"))
        temp_path.chmod(README.stat().st_mode & 0o777)
        temp_path.replace(README)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check for drift without writing files")
    args = parser.parse_args()
    try:
        original = README.read_bytes().decode("utf-8")
        updated = update_region(original, load_tools())
        if original == updated:
            print("README tool list matches data/tools.json.")
            return 0
        if args.check:
            print("README tool list is out of date. Run python3 scripts/generate-readme.py.",
                  file=sys.stderr)
            return 1
        write_readme(updated)
    except (OSError, ValueError) as error:
        print(f"README generation failed: {error}", file=sys.stderr)
        return 1
    print("Updated the README tool list from data/tools.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
