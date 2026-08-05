#!/usr/bin/env python3
"""Validate every Codex skill in this repository without external packages."""

from __future__ import annotations

import re
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / "skills"
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_PATTERN = re.compile(r"\[[^]]+\]\((?!https?://|#)([^)]+)\)")
SECRET_PATTERNS = {
    "OpenAI-style key": re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    "private key": re.compile(r"BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY"),
}


def parse_frontmatter(skill_file: Path) -> tuple[str, str]:
    """Return the name and description from simple SKILL.md frontmatter."""
    text = skill_file.read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)\n---(?:\n|\Z)", text, re.DOTALL)
    if not match:
        raise ValueError("missing YAML frontmatter")
    frontmatter = match.group(1)
    name_match = re.search(r"^name:\s*[\"']?([^\n\"']+)[\"']?\s*$", frontmatter, re.MULTILINE)
    description_match = re.search(r"^description:\s*[\"']?(.+?)[\"']?\s*$", frontmatter, re.MULTILINE)
    if not name_match or not description_match:
        raise ValueError("frontmatter must contain single-line name and description")
    return name_match.group(1).strip(), description_match.group(1).strip()


def validate_links(skill_file: Path) -> list[str]:
    """Return missing local Markdown link targets referenced by SKILL.md."""
    text = skill_file.read_text(encoding="utf-8")
    missing: list[str] = []
    for target in LINK_PATTERN.findall(text):
        clean_target = target.split("#", 1)[0]
        if clean_target and not (skill_file.parent / clean_target).exists():
            missing.append(target)
    return missing


def scan_secrets(skill_dir: Path) -> list[str]:
    """Return potential credential findings in readable skill files."""
    findings: list[str] = []
    for path in skill_dir.rglob("*"):
        if not path.is_file() or path.stat().st_size > 1_000_000:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                findings.append(f"{path.relative_to(REPO_ROOT)}: potential {label}")
    return findings


def validate_skill(skill_dir: Path) -> list[str]:
    """Return validation errors for one skill directory."""
    errors: list[str] = []
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        return ["missing SKILL.md"]
    try:
        name, description = parse_frontmatter(skill_file)
    except ValueError as error:
        return [str(error)]
    if name != skill_dir.name:
        errors.append(f"frontmatter name {name!r} does not match directory")
    if not NAME_PATTERN.fullmatch(name):
        errors.append("name must use lowercase letters, digits, and hyphens")
    if len(description) < 20:
        errors.append("description is too short to provide useful triggering context")
    errors.extend(f"missing linked file: {target}" for target in validate_links(skill_file))
    errors.extend(scan_secrets(skill_dir))
    return errors


def main() -> int:
    """Validate all skills and return a shell-friendly exit status."""
    if not SKILLS_ROOT.is_dir():
        print("FAIL: skills/ directory does not exist")
        return 1
    skill_dirs = sorted(path for path in SKILLS_ROOT.iterdir() if path.is_dir())
    if not skill_dirs:
        print("FAIL: no skill directories found")
        return 1
    failed = False
    for skill_dir in skill_dirs:
        errors = validate_skill(skill_dir)
        if errors:
            failed = True
            print(f"FAIL {skill_dir.name}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {skill_dir.name}")
    print(f"\nValidated {len(skill_dirs)} skill(s).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
