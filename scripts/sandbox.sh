#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
case "$#:${1-}" in
    0:) skills_dir=.agents/skills ;;
    1:gigacode) skills_dir=.gigacode/skills ;;
    *) echo "Usage: $0 [gigacode]" >&2; exit 2 ;;
esac
trial_dir=$(mktemp -d)
project="$trial_dir/CoffeeRun"
mkdir -p "$project/$skills_dir"
cp -R examples/CoffeeRun/. "$project/"
cp -R skills/. "$project/$skills_dir/"

git -C "$project" init -q -b main
git -C "$project" add .
git -C "$project" -c user.name=Sandbox -c user.email=sandbox@example.invalid -c commit.gpgSign=false commit -qm "Start Coffee Run with project skills"

printf '%s\n' "$project"

if [ -t 0 ] && [ -t 1 ]; then
    cd "$project"
    exec "${SHELL:-/bin/sh}" -i
fi
