#!/bin/sh
set -eu

usage() {
    echo "Usage: $0 [--host codex|gigacode|claude] [--skill <name>] <target-project-dir>" >&2
    exit 2
}

host="codex"
skill=""
target=""

while [ "$#" -gt 0 ]; do
    case "$1" in
        --host)
            [ "$#" -ge 2 ] || usage
            host="$2"
            shift 2
            ;;
        --skill)
            [ "$#" -ge 2 ] || usage
            skill="$2"
            shift 2
            ;;
        -h|--help)
            usage
            ;;
        -*)
            usage
            ;;
        *)
            if [ -n "$target" ]; then
                usage
            fi
            target="$1"
            shift
            ;;
    esac
done

[ -n "$target" ] || usage

case "$host" in
    codex) skills_rel=".agents/skills" ;;
    gigacode) skills_rel=".gigacode/skills" ;;
    claude) skills_rel=".claude/skills" ;;
    *)
        echo "Unsupported host: $host (expected codex, gigacode, or claude)" >&2
        exit 2
        ;;
esac

if [ ! -d "$target" ]; then
    echo "Target directory does not exist: $target" >&2
    exit 1
fi

repo_root=$(cd "$(dirname "$0")/.." && pwd)
src_root="$repo_root/skills"
dest_root="$target/$skills_rel"

mkdir -p "$dest_root"

install_one() {
    name="$1"
    src_dir="$src_root/$name"
    if [ ! -d "$src_dir" ]; then
        echo "Skill not found in skills/: $name" >&2
        exit 1
    fi
    rm -rf "$dest_root/$name"
    cp -R "$src_dir" "$dest_root/$name"
}

if [ -n "$skill" ]; then
    install_one "$skill"
    echo "Installed $skill to $dest_root/$skill"
else
    for dir in "$src_root"/*; do
        [ -d "$dir" ] || continue
        install_one "$(basename "$dir")"
    done
    echo "Installed all skills to $dest_root"
fi
