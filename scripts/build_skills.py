#!/usr/bin/env python3
"""Build self-contained skill directories in skills/ from templates/."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "templates"
SKILLS_TEMPLATES_DIR = TEMPLATES_DIR / "skills"
SKILLS_OUT_DIR = ROOT / "skills"

# Declarative mapping of shared reference files copied into specific skill folders.
SHARED_FILES: dict[str, list[str]] = {
    "write-unit-tests": ["shared-files/ios-xcodeproj.md"],
    "write-ui-tests": ["shared-files/ios-xcodeproj.md"],
}

INCLUDE_RE = re.compile(r"\{\{include:([^}|]+)(?:\|([^}]+))?\}\}")
PLACEHOLDER_RE = re.compile(r"\{\{([a-zA-Z0-9_]+)\}\}")


def render_include(match: re.Match[str]) -> str:
    rel_path = match.group(1).strip()
    raw_params = match.group(2)
    include_path = TEMPLATES_DIR / rel_path
    if not include_path.is_file():
        raise FileNotFoundError(f"Included template not found: {include_path}")

    content = include_path.read_text(encoding="utf-8").rstrip("\n")
    params: dict[str, str] = {}
    if raw_params:
        for item in raw_params.split("|"):
            if "=" not in item:
                raise ValueError(f"Invalid include parameter '{item}' in {rel_path}")
            key, value = item.split("=", 1)
            params[key.strip()] = value.replace("\\n", "\n")

    def replace_var(var_match: re.Match[str]) -> str:
        key = var_match.group(1)
        if key not in params:
            raise KeyError(f"Missing parameter '{key}' when including {rel_path}")
        return params[key]

    return PLACEHOLDER_RE.sub(replace_var, content)


def render_skill_template(tmpl_path: Path) -> str:
    raw = tmpl_path.read_text(encoding="utf-8")
    rendered = INCLUDE_RE.sub(render_include, raw)
    # Collapse 3+ consecutive newlines caused by empty optional blocks.
    rendered = re.sub(r"\n{3,}", "\n\n", rendered)
    if not rendered.endswith("\n"):
        rendered += "\n"
    return rendered


def collect_expected_files() -> dict[Path, str]:
    """Return mapping of relative paths under skills/ to expected UTF-8 content."""
    if not SKILLS_TEMPLATES_DIR.is_dir():
        raise FileNotFoundError(f"Templates directory missing: {SKILLS_TEMPLATES_DIR}")

    expected: dict[Path, str] = {}
    for skill_dir in sorted(p for p in SKILLS_TEMPLATES_DIR.iterdir() if p.is_dir()):
        tmpl_path = skill_dir / "SKILL.md.tmpl"
        if not tmpl_path.is_file():
            raise FileNotFoundError(f"Missing SKILL.md.tmpl in {skill_dir}")
        skill_name = skill_dir.name
        expected[Path(skill_name) / "SKILL.md"] = render_skill_template(tmpl_path)

        for shared_rel in SHARED_FILES.get(skill_name, []):
            shared_src = TEMPLATES_DIR / shared_rel
            if not shared_src.is_file():
                raise FileNotFoundError(f"Shared file not found: {shared_src}")
            expected[Path(skill_name) / shared_src.name] = shared_src.read_text(encoding="utf-8")

    return expected


def check_skills(expected: dict[Path, str]) -> list[str]:
    """Return a list of discrepancies between expected files and skills/ on disk."""
    errors: list[str] = []
    if not SKILLS_OUT_DIR.is_dir():
        return [f"Output directory missing: {SKILLS_OUT_DIR}"]

    actual_files = {
        p.relative_to(SKILLS_OUT_DIR)
        for p in SKILLS_OUT_DIR.rglob("*")
        if p.is_file() and not p.name.startswith(".")
    }

    for rel_path in sorted(expected):
        out_path = SKILLS_OUT_DIR / rel_path
        if not out_path.is_file():
            errors.append(f"Missing generated file: skills/{rel_path}")
            continue
        actual_content = out_path.read_text(encoding="utf-8")
        if actual_content != expected[rel_path]:
            errors.append(f"Out-of-date generated file: skills/{rel_path}")

    for extra_path in sorted(actual_files - set(expected)):
        errors.append(f"Unexpected extra file in skills/: skills/{extra_path}")

    return errors


def write_skills(expected: dict[Path, str]) -> None:
    expected_set = set(expected)
    if SKILLS_OUT_DIR.is_dir():
        for existing in sorted(SKILLS_OUT_DIR.rglob("*"), reverse=True):
            if existing.is_file() and not existing.name.startswith("."):
                rel = existing.relative_to(SKILLS_OUT_DIR)
                if rel not in expected_set:
                    existing.unlink()
            elif existing.is_dir() and existing != SKILLS_OUT_DIR:
                try:
                    existing.rmdir()
                except OSError:
                    pass

    for rel_path, content in sorted(expected.items()):
        out_path = SKILLS_OUT_DIR / rel_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build skills/ from templates/.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify skills/ matches templates/ without writing files.",
    )
    args = parser.parse_args()

    expected = collect_expected_files()
    if args.check:
        errors = check_skills(expected)
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            print("Run 'make build-skills' to regenerate skills/.", file=sys.stderr)
            return 1
        print(f"OK: {len(expected)} generated files in skills/ are up to date.")
        return 0

    write_skills(expected)
    print(f"Built {len(expected)} files into skills/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
