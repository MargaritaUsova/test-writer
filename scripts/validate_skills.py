#!/usr/bin/env python3
"""Tier 1 static validator for generated skills/."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from build_skills import SKILLS_OUT_DIR, check_skills, collect_expected_files

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
UNRESOLVED_TMPL_RE = re.compile(r"\{\{[^}]+\}\}")
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)


def parse_frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError("Missing or malformed YAML frontmatter")
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"Invalid frontmatter line: {line}")
        key, val = line.split(":", 1)
        fields[key.strip()] = val.strip().strip("'\"")
    return fields


def validate_skill_dir(skill_dir: Path, errors: list[str]) -> None:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        errors.append(f"{skill_dir.name}: missing SKILL.md")
        return

    text = skill_md.read_text(encoding="utf-8")
    try:
        fm = parse_frontmatter(text)
    except ValueError as exc:
        errors.append(f"{skill_dir.name}/SKILL.md: {exc}")
        return

    name = fm.get("name", "")
    description = fm.get("description", "")
    if not name:
        errors.append(f"{skill_dir.name}/SKILL.md: frontmatter 'name' is empty")
    elif name != skill_dir.name:
        errors.append(
            f"{skill_dir.name}/SKILL.md: frontmatter name '{name}' != directory name '{skill_dir.name}'"
        )
    if not description:
        errors.append(f"{skill_dir.name}/SKILL.md: frontmatter 'description' is empty")

    for md_file in sorted(skill_dir.rglob("*.md")):
        md_text = md_file.read_text(encoding="utf-8")
        rel_md = md_file.relative_to(SKILLS_OUT_DIR)

        if UNRESOLVED_TMPL_RE.search(md_text):
            errors.append(f"skills/{rel_md}: contains unresolved template markers '{{{{...}}}}'")

        text_no_code = CODE_FENCE_RE.sub("", md_text)
        for link_match in MD_LINK_RE.finditer(text_no_code):
            raw_target = link_match.group(1).strip()
            if raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path_str = raw_target.split("#", 1)[0]
            resolved = (md_file.parent / target_path_str).resolve()
            try:
                resolved.relative_to(SKILLS_OUT_DIR.resolve())
            except ValueError:
                errors.append(
                    f"skills/{rel_md}: link '{raw_target}' escapes skills/ directory"
                )
                continue
            if not resolved.exists():
                errors.append(f"skills/{rel_md}: broken link '{raw_target}'")


def main() -> int:
    errors: list[str] = []

    expected = collect_expected_files()
    errors.extend(check_skills(expected))

    if not SKILLS_OUT_DIR.is_dir():
        errors.append(f"Missing directory: {SKILLS_OUT_DIR}")
    else:
        skill_dirs = sorted(p for p in SKILLS_OUT_DIR.iterdir() if p.is_dir())
        if not skill_dirs:
            errors.append("No skill directories found in skills/")
        for skill_dir in skill_dirs:
            validate_skill_dir(skill_dir, errors)

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print(f"OK: validated {len(skill_dirs)} skills in skills/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
