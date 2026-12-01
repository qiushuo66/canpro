"""Validate CANPro design profiles and repository-local Markdown links."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
FD_LENGTHS = set(range(9)) | {12, 16, 20, 24, 32, 48, 64}
HEX_ID = re.compile(r"0[xX][0-9a-fA-F]+\Z")
MARKDOWN_LINK = re.compile(r"!?\[[^\]\n]*\]\(([^)\n]+)\)")


def is_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def parse_standard_id(value: object) -> int | None:
    if not isinstance(value, str) or not HEX_ID.fullmatch(value):
        return None
    parsed = int(value, 16)
    return parsed if 0 <= parsed <= 0x7FF else None


def validate_profile(profile: object) -> list[str]:
    """Check the initial design schema, without loading any device driver."""
    if not isinstance(profile, dict):
        return ["profile must be a JSON object"]
    errors: list[str] = []
    if not is_integer(profile.get("schema_version")) or profile["schema_version"] != 1:
        errors.append("schema_version must be integer 1")
    if not isinstance(profile.get("name"), str) or not profile["name"].strip():
        errors.append("name must be a non-empty string")
    protocol = profile.get("protocol")
    if protocol not in ("classic_can", "can_fd"):
        errors.append("protocol must be classic_can or can_fd")
    if profile.get("frame_format") != "standard":
        errors.append("the initial schema supports standard 11-bit IDs only")

    channels = profile.get("channels")
    if not isinstance(channels, list) or len(channels) != 2:
        errors.append("exactly two channels must be configured")
        channels = channels if isinstance(channels, list) else []
    channel_names: set[str] = set()
    for index, channel in enumerate(channels):
        prefix = f"channels[{index}]"
        if not isinstance(channel, dict):
            errors.append(f"{prefix} must be an object")
            continue
        name = channel.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{prefix}.name must be a non-empty string")
        elif name in channel_names:
            errors.append(f"{prefix}.name duplicates {name}")
        else:
            channel_names.add(name)
        nominal = channel.get("nominal_bitrate")
        if not is_integer(nominal) or not 0 < nominal <= 1_000_000:
            errors.append(f"{prefix}.nominal_bitrate must be in 1..1000000")
        if protocol == "classic_can":
            if "data_bitrate" in channel or "bitrate_switch" in channel:
                errors.append(f"{prefix}: classic_can must not configure FD timing")
        elif protocol == "can_fd":
            data_rate = channel.get("data_bitrate")
            if not is_integer(data_rate) or not 0 < data_rate <= 8_000_000:
                errors.append(f"{prefix}.data_bitrate must be in 1..8000000")
            elif is_integer(nominal) and data_rate < nominal:
                errors.append(f"{prefix}.data_bitrate must not be below nominal_bitrate")
            if not isinstance(channel.get("bitrate_switch"), bool):
                errors.append(f"{prefix}.bitrate_switch must be a boolean")

    routes = profile.get("routes")
    if not isinstance(routes, list) or not routes:
        errors.append("routes must be a non-empty list")
        routes = routes if isinstance(routes, list) else []
    route_names: set[str] = set()
    forwarding: dict[tuple[str, int], tuple[str, int]] = {}
    for index, route in enumerate(routes):
        prefix = f"routes[{index}]"
        if not isinstance(route, dict):
            errors.append(f"{prefix} must be an object")
            continue
        name = route.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{prefix}.name must be a non-empty string")
        elif name in route_names:
            errors.append(f"{prefix}.name duplicates {name}")
        else:
            route_names.add(name)
        source, target = route.get("source"), route.get("target")
        valid_channels = (
            isinstance(source, str) and source in channel_names
            and isinstance(target, str) and target in channel_names
        )
        if not valid_channels:
            errors.append(f"{prefix} references an unknown channel")
        elif source == target:
            errors.append(f"{prefix} source and target must differ")
        match_id = parse_standard_id(route.get("match_id"))
        rewrite_id = parse_standard_id(route.get("rewrite_id"))
        if match_id is None or rewrite_id is None:
            errors.append(f"{prefix} IDs must be hexadecimal strings in 0x000..0x7FF")
        length = route.get("payload_length")
        valid_length = (
            is_integer(length)
            and length in (FD_LENGTHS if protocol == "can_fd" else range(9))
        )
        if not valid_length:
            errors.append(f"{prefix}.payload_length is not valid for {protocol}")
        if route.get("payload_policy") != "preserve":
            errors.append(f"{prefix}.payload_policy must be preserve")
        if valid_channels and match_id is not None and rewrite_id is not None:
            key = (source, match_id)
            if key in forwarding:
                errors.append(f"{prefix} duplicates a source channel and match_id")
            else:
                forwarding[key] = (target, rewrite_id)

    # IDs are part of each graph node: valid two-way routes are not a cycle
    # unless their rewritten output IDs actually re-enter a matching rule.
    visited: set[tuple[str, int]] = set()
    for start in forwarding:
        path: set[tuple[str, int]] = set()
        node = start
        while node in forwarding and node not in visited:
            if node in path:
                errors.append(f"forwarding cycle reaches {node[0]}:0x{node[1]:X}")
                break
            path.add(node)
            node = forwarding[node]
        visited.update(path)
    return errors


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
    if not profiles:
        errors.append("no example profiles found in configs/")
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
