#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
case "$#:${1-}" in
    0:) host="codex" ;;
    1:codex|1:gigacode|1:claude) host="$1" ;;
    *) echo "Usage: $0 [codex|gigacode|claude]" >&2; exit 2 ;;
esac

trial_dir=$(mktemp -d)
project="$trial_dir/CoffeeRun"
mkdir -p "$project"
cp -R examples/CoffeeRun/. "$project/"
./scripts/install.sh --host "$host" "$project" >/dev/null

git -C "$project" init -q -b main
git -C "$project" add .
git -C "$project" -c user.name=Sandbox -c user.email=sandbox@example.invalid -c commit.gpgSign=false commit -qm "Start Coffee Run with project skills"

printf '%s\n' "$project"

if [ -t 0 ] && [ -t 1 ]; then
    cd "$project"
    exec "${SHELL:-/bin/sh}" -i
fi
