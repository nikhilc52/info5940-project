"""Enforce approved per-unit line and branch coverage targets."""

from __future__ import annotations

import json
import sys
from pathlib import Path


UNIT_PREFIXES = {
    "Unit 1": "src/shared_contracts_and_public_data_foundations/",
    "Unit 2": "src/aidvisor/planning/",
    "Unit 3": "src/aidvisor/agent/",
}
MIN_LINE_PERCENT = 80.0
MIN_BRANCH_PERCENT = 70.0


def main(report_path: str) -> int:
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    failures = []
    for unit, prefix in UNIT_PREFIXES.items():
        files = [
            item["summary"]
            for path, item in report["files"].items()
            if path.replace("\\", "/").startswith(prefix)
        ]
        statements = sum(item["num_statements"] for item in files)
        branches = sum(item["num_branches"] for item in files)
        if statements == 0 or branches == 0:
            print(f"{unit}: coverage report is missing source or branch data")
            failures.append(unit)
            continue
        line_percent = 100 * sum(item["covered_lines"] for item in files) / statements
        branch_percent = 100 * sum(item["covered_branches"] for item in files) / branches
        status = "PASS" if line_percent >= MIN_LINE_PERCENT and branch_percent >= MIN_BRANCH_PERCENT else "FAIL"
        print(f"{unit}: {line_percent:.2f}% line, {branch_percent:.2f}% branch — {status}")
        if status == "FAIL":
            failures.append(unit)
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python scripts/check_coverage.py <coverage-json>")
    raise SystemExit(main(sys.argv[1]))
