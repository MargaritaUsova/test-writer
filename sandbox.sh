#!/bin/sh
set -eu

cd "$(dirname "$0")"
make -s package >&2
trial_dir=$(mktemp -d)
project="$trial_dir/CoffeeRun"
mkdir -p "$project/.agents/skills"
cp -R examples/CoffeeRun/. "$project/"
tar -xzf build/test-writer-skills.tar.gz -C "$project/.agents/skills"

git -C "$project" init -q -b main
git -C "$project" add .
git -C "$project" -c user.name=Sandbox -c user.email=sandbox@example.invalid -c commit.gpgSign=false commit -qm "Start Coffee Run with project skills"
git -C "$project" switch -qc sandbox

printf '%s\n' "$project"
