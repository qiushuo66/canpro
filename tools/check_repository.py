"""Validate the TC-A01 temperature trace and repository-local Markdown links."""

from __future__ import annotations

import json
import math
from pathlib import Path
import re
import sys
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"!?\[[^\]\n]*\]\(([^)\n]+)\)")


def validate_profile(profile: object) -> list[str]:
    """Check the fixture format, without predicting the controller's output."""
    if not isinstance(profile, dict) or set(profile) != {
        "case_id", "temperatures_c", "expected_requests"
    }:
        return ["expected only case_id, temperatures_c and expected_requests"]
    if profile["case_id"] != "TC-A01":
        return ["case_id must be TC-A01"]
    temps, requests = profile["temperatures_c"], profile["expected_requests"]
    if (not isinstance(temps, list) or not temps or not isinstance(requests, list)
            or len(temps) != len(requests)):
        return ["temperatures and requests need matching non-empty lists"]
    issues = []
    for i, (value, request) in enumerate(zip(temps, requests)):
        if (type(value) not in (float, int) or not -55 <= value <= 125
                or not math.isfinite(value) or value * 16 != int(value * 16)):
            issues.append(f"temperature[{i}] must be -55..125 C on the 1/16 C grid")
        if request not in ("ON", "OFF", "UNDECIDED"):
            issues.append(f"invalid request at step {i}")
    return issues


def check_markdown_links(root: Path) -> list[str]:
    errors: list[str] = []
    for path in sorted(root.rglob("*.md")):
        if any(part in {".git", ".venv", "build", "outputs"} for part in path.relative_to(root).parts):
            continue
        text = path.read_text(encoding="utf-8")
        # Do not interpret illustrative code blocks as live Markdown links.
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        for match in MARKDOWN_LINK.finditer(text):
            target = match.group(1).strip().strip("<>")
            if re.match(r"[a-zA-Z]:[\\/]", target):
                errors.append(f"{path.relative_to(root)}: non-portable local link {target}")
                continue
            if target.startswith(("https://", "http://", "mailto:", "#")):
                continue
            target = unquote(target.split("#", 1)[0])
            if not target:
                continue
            resolved = (root / target.lstrip("/") if target.startswith("/") else path.parent / target).resolve()
            if not resolved.is_relative_to(root.resolve()) or not resolved.exists():
                errors.append(f"{path.relative_to(root)}: unresolved link {target}")
    return errors


def main() -> int:
    if sys.version_info < (3, 11):
        print("Python 3.11 or newer is required.", file=sys.stderr)
        return 2
    errors: list[str] = []
    profiles = sorted((ROOT / "configs").glob("*.example.json"))
    if ROOT / "configs/thermal.example.json" not in profiles:
        errors.append("missing configs/thermal.example.json")
    for path in profiles:
        try:
            profile = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
            continue
        issues = validate_profile(profile)
        errors.extend(f"{path.relative_to(ROOT)}: {issue}" for issue in issues)
        if not issues:
            print(f"OK configuration: {path.relative_to(ROOT).as_posix()}")
    errors.extend(check_markdown_links(ROOT))
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        return 1
    print("OK repository links and example configurations (no hardware verification).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
