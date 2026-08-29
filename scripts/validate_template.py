#!/usr/bin/env python3
"""Validate portability and documentation without third-party dependencies."""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]

TEXT_SUFFIXES = {
    ".cfg",
    ".editorconfig",
    ".gitattributes",
    ".gitignore",
    ".json",
    ".md",
    ".py",
    ".sh",
    ".txt",
    ".yaml",
    ".yml",
}

REQUIRED_FILES = {
    "README.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "SUPPORT.md",
    "CHANGELOG.md",
    "docs/SETUP.md",
    "docs/PROJECT_BRIEF.md",
    "docs/ROADMAP.md",
    "docs/DECISION_LOG.md",
    "docs/assets/social-preview.png",
    ".github/ISSUE_TEMPLATE/bug.yml",
    ".github/ISSUE_TEMPLATE/feature.yml",
    ".github/ISSUE_TEMPLATE/documentation.yml",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ruleset-main.json",
    ".github/workflows/quality.yml",
    ".devcontainer/devcontainer.json",
}

BILINGUAL_FILES = {
    "README.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "SUPPORT.md",
    "docs/SETUP.md",
    "docs/PROJECT_BRIEF.md",
    "docs/ROADMAP.md",
    "src/README.md",
    "tests/README.md",
    "examples/README.md",
}

ALLOWED_PLACEHOLDERS = {
    "PROJECT_NAME",
    "PROJECT_DESCRIPTION",
    "CONTACT_CHANNEL",
}

FORBIDDEN_PATTERNS = {
    "absolute GitHub repository URL": re.compile(
        r"https?://github\.com/[^/\s)]+/[^/\s)#]+", re.IGNORECASE
    ),
    "email address": re.compile(
        r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE
    ),
    "local Windows path": re.compile(r"\b[A-Z]:\\(?:Users|Documents|Repos)\\", re.IGNORECASE),
    "dynamic repository badge": re.compile(
        r"(?:img\.shields\.io/github/(?:actions|stars|forks|issues)|actions/workflows/.+badge\.svg)",
        re.IGNORECASE,
    ),
    "owner-specific sponsorship link": re.compile(
        r"https?://github\.com/sponsors/", re.IGNORECASE
    ),
}

MARKDOWN_LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)]+)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
PLACEHOLDER = re.compile(r"(?<!\$)\{\{\s*([^{}]+?)\s*\}\}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--forbid-text",
        action="append",
        default=[],
        help="Additional owner, organization, or repository text to reject.",
    )
    return parser.parse_args()


def text_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.name in {".editorconfig", ".gitattributes", ".gitignore"}:
            files.append(path)
        elif path.suffix.lower() in TEXT_SUFFIXES:
            files.append(path)
    return sorted(files)


def read_text(path: Path, errors: list[str]) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        errors.append(f"{path.relative_to(ROOT)}: cannot read UTF-8 text: {exc}")
        return ""


def markdown_headings(text: str) -> list[tuple[int, str]]:
    headings: list[tuple[int, str]] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING.match(line)
        if match:
            headings.append((len(match.group(1)), match.group(2)))
    return headings


def slugify(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value)
    value = value.replace("`", "").strip().lower()
    value = "".join(char for char in value if not unicodedata.category(char).startswith("P") or char in "-_")
    value = re.sub(r"\s+", "-", value)
    return re.sub(r"-+", "-", value).strip("-")


def heading_anchors(text: str) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for _, heading in markdown_headings(text):
        base = slugify(heading)
        count = counts.get(base, 0)
        anchor = base if count == 0 else f"{base}-{count}"
        counts[base] = count + 1
        anchors.add(anchor)
    return anchors


def validate_markdown(path: Path, text: str, errors: list[str]) -> None:
    relative = path.relative_to(ROOT)
    headings = markdown_headings(text)
    if headings and headings[0][0] != 1:
        errors.append(f"{relative}: first heading must be level 1")
    for previous, current in zip(headings, headings[1:]):
        if current[0] > previous[0] + 1:
            errors.append(
                f"{relative}: heading level jumps from {previous[0]} to {current[0]}"
            )

    current_anchors = heading_anchors(text)
    for marker, label, raw_target in MARKDOWN_LINK.findall(text):
        target = raw_target.strip().split(" ")[0].strip("<>")
        if marker == "!" and not label.strip():
            errors.append(f"{relative}: image is missing alternative text")
        if not target or re.match(r"^(?:https?|mailto):", target, re.IGNORECASE):
            continue

        path_part, separator, anchor = target.partition("#")
        if not path_part:
            if anchor and unquote(anchor).lower() not in current_anchors:
                errors.append(f"{relative}: missing local heading anchor #{anchor}")
            continue

        resolved = (path.parent / unquote(path_part)).resolve()
        try:
            resolved.relative_to(ROOT.resolve())
        except ValueError:
            errors.append(f"{relative}: link escapes repository: {target}")
            continue

        if not resolved.exists():
            errors.append(f"{relative}: missing relative link target: {target}")
            continue

        if separator and anchor and resolved.suffix.lower() == ".md":
            linked_text = read_text(resolved, errors)
            if unquote(anchor).lower() not in heading_anchors(linked_text):
                errors.append(f"{relative}: missing heading anchor in {target}")


def validate_issue_forms(errors: list[str]) -> None:
    form_dir = ROOT / ".github" / "ISSUE_TEMPLATE"
    for path in sorted(form_dir.glob("*.yml")):
        if path.name == "config.yml":
            continue
        text = read_text(path, errors)
        for key in ("name:", "description:", "body:"):
            if not re.search(rf"(?m)^{re.escape(key)}", text):
                errors.append(f"{path.relative_to(ROOT)}: missing top-level {key}")
        if re.search(r"(?m)^(?:labels|assignees):", text):
            errors.append(
                f"{path.relative_to(ROOT)}: forms must not depend on existing labels or assignees"
            )
        if "/" not in re.search(r"(?m)^name:\s*(.+)$", text).group(1):
            errors.append(f"{path.relative_to(ROOT)}: form name must be bilingual")


def validate_png(errors: list[str]) -> None:
    path = ROOT / "docs" / "assets" / "social-preview.png"
    if not path.exists():
        return
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n" or len(data) < 24:
        errors.append("docs/assets/social-preview.png: invalid PNG file")
        return
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1280, 640):
        errors.append(
            "docs/assets/social-preview.png: expected 1280x640, "
            f"found {width}x{height}"
        )


def main() -> int:
    args = parse_args()
    errors: list[str] = []

    for required in sorted(REQUIRED_FILES):
        if not (ROOT / required).exists():
            errors.append(f"missing required file: {required}")

    contents: dict[Path, str] = {}
    for path in text_files():
        text = read_text(path, errors)
        contents[path] = text
        relative = path.relative_to(ROOT)

        if text and not text.endswith("\n"):
            errors.append(f"{relative}: file must end with a newline")
        for line_number, line in enumerate(text.splitlines(), start=1):
            if line != line.rstrip():
                errors.append(f"{relative}:{line_number}: trailing whitespace")

        for description, pattern in FORBIDDEN_PATTERNS.items():
            if pattern.search(text):
                errors.append(f"{relative}: contains {description}")

        for forbidden in args.forbid_text:
            if forbidden and forbidden.casefold() in text.casefold():
                errors.append(f"{relative}: contains forbidden owner-specific text")

        for placeholder in PLACEHOLDER.findall(text):
            if placeholder.strip() not in ALLOWED_PLACEHOLDERS:
                errors.append(f"{relative}: unsupported placeholder token: {placeholder}")

        if path.suffix.lower() == ".json":
            try:
                json.loads(text)
            except json.JSONDecodeError as exc:
                errors.append(f"{relative}: invalid JSON: {exc}")

        if path.suffix.lower() == ".md":
            validate_markdown(path, text, errors)

    readme = contents.get(ROOT / "README.md", "")
    for placeholder in sorted(ALLOWED_PLACEHOLDERS):
        expected_token = "{" * 2 + placeholder + "}" * 2
        if expected_token not in readme:
            errors.append(f"README.md: missing required placeholder {placeholder}")

    for relative in sorted(BILINGUAL_FILES):
        text = contents.get(ROOT / relative, "")
        if "## English" not in text or "## Español" not in text:
            errors.append(f"{relative}: missing English or Español section")

    validate_issue_forms(errors)
    validate_png(errors)

    if errors:
        print("Template validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        f"Template validation passed: {len(contents)} text files checked; "
        "documentation, portability, JSON, issue forms, and image dimensions are valid."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
