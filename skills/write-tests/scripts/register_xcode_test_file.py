#!/usr/bin/env python3
"""Safely register an existing Swift test file in a classic Xcode project.pbxproj.

Supports:
- Xcode 16+ PBXFileSystemSynchronizedRootGroup detection (no edit needed)
- Classic PBXGroup + PBXFileReference + PBXBuildFile + PBXSourcesBuildPhase updates
- Idempotent re-runs and automatic plutil -lint rollback on syntax error
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import subprocess
import sys
from pathlib import Path


def parse_pbxproj_json(pbxproj_path: Path) -> dict:
    proc = subprocess.run(
        ["plutil", "-convert", "json", "-o", "-", str(pbxproj_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to parse {pbxproj_path} with plutil: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def lint_pbxproj(pbxproj_path: Path) -> tuple[bool, str]:
    proc = subprocess.run(
        ["plutil", "-lint", str(pbxproj_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode == 0, (proc.stdout + proc.stderr).strip()


def quote_pbx_string(value: str) -> str:
    if re.fullmatch(r"[A-Za-z0-9_./-]+", value):
        return value
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def generate_id(existing_ids: set[str]) -> str:
    while True:
        candidate = secrets.token_hex(12).upper()
        if candidate not in existing_ids:
            existing_ids.add(candidate)
            return candidate


def resolve_group_paths(
    objects: dict,
    group_id: str,
    current_dir: Path,
    source_root: Path,
    out: dict[str, Path],
) -> None:
    obj = objects.get(group_id)
    if not obj or obj.get("isa") != "PBXGroup":
        return

    source_tree = obj.get("sourceTree", "<group>")
    group_path = obj.get("path")

    if source_tree == "SOURCE_ROOT":
        next_dir = source_root / group_path if group_path else source_root
    elif source_tree == "<group>":
        next_dir = current_dir / group_path if group_path else current_dir
    else:
        next_dir = current_dir

    next_dir = next_dir.resolve()
    out[group_id] = next_dir

    for child_id in obj.get("children", []):
        child = objects.get(child_id)
        if child and child.get("isa") == "PBXGroup":
            resolve_group_paths(objects, child_id, next_dir, source_root, out)


def resolve_file_ref_path(
    objects: dict,
    main_group_id: str,
    source_root: Path,
    group_dirs: dict[str, Path],
) -> dict[str, Path]:
    """Map PBXFileReference IDs to their resolved on-disk paths."""
    parent_group: dict[str, str] = {}
    for gid, gobj in objects.items():
        if gobj.get("isa") == "PBXGroup":
            for child_id in gobj.get("children", []):
                parent_group[child_id] = gid

    resolved: dict[str, Path] = {}
    for oid, obj in objects.items():
        if obj.get("isa") != "PBXFileReference":
            continue
        path_val = obj.get("path")
        if not path_val:
            continue
        source_tree = obj.get("sourceTree", "<group>")
        if source_tree == "SOURCE_ROOT":
            resolved[oid] = (source_root / path_val).resolve()
        elif source_tree == "<group>":
            base = group_dirs.get(parent_group.get(oid, main_group_id), source_root)
            resolved[oid] = (base / path_val).resolve()
        elif source_tree == "<absolute>":
            resolved[oid] = Path(path_val).resolve()
    return resolved


def find_synced_group_match(
    objects: dict,
    target_obj: dict,
    source_root: Path,
    file_path: Path,
) -> Path | None:
    for sync_id in target_obj.get("fileSystemSynchronizedGroups", []):
        sync_obj = objects.get(sync_id)
        if not sync_obj:
            continue
        sync_path_str = sync_obj.get("path", "")
        sync_dir = (source_root / sync_path_str).resolve()
        try:
            file_path.relative_to(sync_dir)
            return sync_dir
        except ValueError:
            continue
    return None


def scan_balanced(text: str, open_idx: int, open_ch: str, close_ch: str) -> int:
    """Return index of matching close_ch for open_ch at open_idx, respecting strings and comments."""
    depth = 0
    i = open_idx
    n = len(text)
    in_string = False
    while i < n:
        ch = text[i]
        if in_string:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_string = False
            i += 1
            continue

        if ch == '"':
            in_string = True
            i += 1
            continue
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = end + 2 if end != -1 else n
            continue
        if text.startswith("//", i):
            end = text.find("\n", i + 2)
            i = end + 1 if end != -1 else n
            continue

        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError(f"Unbalanced {open_ch}{close_ch} starting at offset {open_idx}")


def find_object_block(text: str, obj_id: str) -> tuple[int, int]:
    pattern = re.compile(
        rf"(?:^|[;\s{{}}]){re.escape(obj_id)}(?:\s*/\*(?:[^*]|\*(?!/))*\*/)?\s*=\s*\{{",
        re.MULTILINE,
    )
    match = pattern.search(text)
    if not match:
        raise ValueError(f"Object definition not found for ID: {obj_id}")
    brace_start = match.end() - 1
    brace_end = scan_balanced(text, brace_start, "{", "}")
    return brace_start, brace_end


def append_to_list_field(text: str, obj_id: str, field_name: str, entry: str) -> str:
    brace_start, brace_end = find_object_block(text, obj_id)
    block = text[brace_start : brace_end + 1]
    field_match = re.search(rf"\b{re.escape(field_name)}\s*=\s*\(", block)
    if not field_match:
        raise ValueError(f"Field '{field_name}' not found inside object {obj_id}")

    paren_start = brace_start + field_match.end() - 1
    paren_end = scan_balanced(text, paren_start, "(", ")")
    inner = text[paren_start + 1 : paren_end]

    if "\n" in inner:
        indent_match = re.search(r"\n([ \t]+)\S", inner)
        item_indent = indent_match.group(1) if indent_match else "\t\t\t\t"
        close_indent_match = re.search(r"\n([ \t]*)$", inner)
        close_indent = close_indent_match.group(1) if close_indent_match else "\t\t\t"
        stripped = inner.rstrip(" \t\n")
        prefix = "" if not stripped else ("" if stripped.endswith(",") else ",")
        insertion = f"{prefix}\n{item_indent}{entry},\n{close_indent}"
        return text[: paren_start + 1 + len(stripped)] + insertion + text[paren_end:]

    stripped = inner.strip()
    if not stripped:
        return text[: paren_start + 1] + f"{entry}," + text[paren_end:]
    sep = " " if stripped.endswith(",") else ", "
    return text[:paren_end] + f"{sep}{entry}," + text[paren_end:]


def insert_object_entry(text: str, section_name: str, entry_line: str) -> str:
    end_marker = f"/* End {section_name} section */"
    marker_idx = text.find(end_marker)
    if marker_idx != -1:
        line_start = text.rfind("\n", 0, marker_idx)
        insert_pos = line_start + 1 if line_start != -1 else marker_idx
        indent = "    " if "\n    " in text[:marker_idx] and "\n\t\t" not in text[:marker_idx] else "\t\t"
        return text[:insert_pos] + f"{indent}{entry_line}\n" + text[insert_pos:]

    objects_match = re.search(r"\bobjects\s*=\s*\{", text)
    if not objects_match:
        raise ValueError("Could not find 'objects = {' block in project.pbxproj")
    obj_start = objects_match.end() - 1
    obj_end = scan_balanced(text, obj_start, "{", "}")
    line_start = text.rfind("\n", 0, obj_end)
    insert_pos = line_start + 1 if line_start != -1 else obj_end
    indent = "    " if "\n    " in text[obj_start:obj_end] else "\t\t"
    return text[:insert_pos] + f"{indent}{entry_line}\n" + text[insert_pos:]


def pick_target_group(
    group_dirs: dict[str, Path],
    main_group_id: str,
    objects: dict,
    file_path: Path,
    target_name: str,
    group_hint: str | None,
) -> tuple[str, Path]:
    file_dir = file_path.parent.resolve()
    candidates: list[tuple[int, bool, str, Path]] = []

    for gid, gdir in group_dirs.items():
        try:
            rel = file_dir.relative_to(gdir)
        except ValueError:
            continue
        gobj = objects[gid]
        gname = gobj.get("name") or gobj.get("path") or ""
        hint_match = False
        if group_hint:
            hint_match = gname == group_hint or str(gdir).endswith(f"/{group_hint}")
        else:
            hint_match = gname == target_name
        # Prefer deeper directory match, then group name/hint match
        candidates.append((len(gdir.parts), hint_match, gid, gdir))

    if candidates:
        candidates.sort(key=lambda item: (item[0], item[1]), reverse=True)
        _, _, best_id, best_dir = candidates[0]
        return best_id, best_dir

    return main_group_id, group_dirs[main_group_id]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Register a Swift test file in an Xcode project.pbxproj target."
    )
    parser.add_argument("--project", required=True, help="Path to .xcodeproj or project.pbxproj")
    parser.add_argument("--target", required=True, help="Target name (e.g., CoffeeRunTests)")
    parser.add_argument("--file", required=True, help="Path to the .swift file to register")
    parser.add_argument("--group", default=None, help="Optional PBXGroup name/path hint")
    parser.add_argument("--dry-run", action="store_true", help="Inspect without writing changes")
    args = parser.parse_args()

    proj_input = Path(args.project).resolve()
    pbxproj_path = proj_input / "project.pbxproj" if proj_input.is_dir() else proj_input
    if not pbxproj_path.is_file():
        print(f"Error: project.pbxproj not found at {pbxproj_path}", file=sys.stderr)
        return 1

    xcodeproj_dir = pbxproj_path.parent
    source_root = xcodeproj_dir.parent.resolve()
    file_path = Path(args.file).resolve()
    if not file_path.is_file():
        print(f"Error: file does not exist on disk: {file_path}", file=sys.stderr)
        return 1

    data = parse_pbxproj_json(pbxproj_path)
    objects: dict = data.get("objects", {})
    root_id: str = data.get("rootObject", "")
    root_obj = objects.get(root_id, {})
    main_group_id: str = root_obj.get("mainGroup", "")

    targets = {
        obj.get("name"): oid
        for oid, obj in objects.items()
        if obj.get("isa") == "PBXNativeTarget"
    }
    if args.target not in targets:
        available = ", ".join(sorted(k for k in targets if k)) or "(none)"
        print(
            f"Error: target '{args.target}' not found in {pbxproj_path}. Available targets: {available}",
            file=sys.stderr,
        )
        return 2

    target_id = targets[args.target]
    target_obj = objects[target_id]

    synced_dir = find_synced_group_match(objects, target_obj, source_root, file_path)
    if synced_dir is not None:
        print(
            f"OK: {file_path.name} is inside Xcode synchronized group '{synced_dir}'; "
            "no project.pbxproj edit needed."
        )
        return 0

    sources_phase_id = None
    for phase_id in target_obj.get("buildPhases", []):
        phase = objects.get(phase_id)
        if phase and phase.get("isa") == "PBXSourcesBuildPhase":
            sources_phase_id = phase_id
            break
    if not sources_phase_id:
        print(
            f"Error: target '{args.target}' has no PBXSourcesBuildPhase.",
            file=sys.stderr,
        )
        return 1

    group_dirs: dict[str, Path] = {}
    resolve_group_paths(objects, main_group_id, source_root, source_root, group_dirs)
    resolved_refs = resolve_file_ref_path(objects, main_group_id, source_root, group_dirs)

    existing_file_ref_id = next(
        (rid for rid, rpath in resolved_refs.items() if rpath == file_path),
        None,
    )

    sources_phase = objects[sources_phase_id]
    existing_build_file_id = None
    if existing_file_ref_id:
        for bf_id in sources_phase.get("files", []):
            bf_obj = objects.get(bf_id)
            if bf_obj and bf_obj.get("fileRef") == existing_file_ref_id:
                existing_build_file_id = bf_id
                break

    if existing_file_ref_id and existing_build_file_id:
        print(f"OK: {file_path.name} is already registered in target '{args.target}'.")
        return 0

    group_id, group_dir = pick_target_group(
        group_dirs, main_group_id, objects, file_path, args.target, args.group
    )
    rel_from_group = os.path.relpath(file_path, group_dir).replace(os.sep, "/")

    if args.dry_run:
        print(
            f"DRY-RUN: would register {file_path.name} (rel='{rel_from_group}' in group {group_id}) "
            f"into target '{args.target}' (sources phase {sources_phase_id})."
        )
        return 0

    original_text = pbxproj_path.read_text(encoding="utf-8")
    updated_text = original_text
    existing_ids = set(objects.keys())
    filename = file_path.name

    try:
        if existing_file_ref_id is None:
            file_ref_id = generate_id(existing_ids)
            file_ref_entry = (
                f'{file_ref_id} /* {filename} */ = '
                f'{{isa = PBXFileReference; lastKnownFileType = sourcecode.swift; '
                f'path = {quote_pbx_string(rel_from_group)}; sourceTree = "<group>";}};'
            )
            updated_text = insert_object_entry(updated_text, "PBXFileReference", file_ref_entry)
            updated_text = append_to_list_field(
                updated_text, group_id, "children", f"{file_ref_id} /* {filename} */"
            )
        else:
            file_ref_id = existing_file_ref_id

        build_file_id = generate_id(existing_ids)
        build_file_entry = (
            f"{build_file_id} /* {filename} in Sources */ = "
            f"{{isa = PBXBuildFile; fileRef = {file_ref_id} /* {filename} */;}};"
        )
        updated_text = insert_object_entry(updated_text, "PBXBuildFile", build_file_entry)
        updated_text = append_to_list_field(
            updated_text,
            sources_phase_id,
            "files",
            f"{build_file_id} /* {filename} in Sources */",
        )

        pbxproj_path.write_text(updated_text, encoding="utf-8")
        ok, lint_output = lint_pbxproj(pbxproj_path)
        if not ok:
            pbxproj_path.write_text(original_text, encoding="utf-8")
            print(f"Error: plutil -lint failed after edit; rolled back.\n{lint_output}", file=sys.stderr)
            return 1
    except Exception as exc:
        pbxproj_path.write_text(original_text, encoding="utf-8")
        print(f"Error: failed to update {pbxproj_path}; rolled back. {exc}", file=sys.stderr)
        return 1

    print(f"Registered {file_path.name} in target '{args.target}' ({pbxproj_path}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
