#!/bin/sh
set -eu
hardware="${1:?Usage: sh scripts/run-pilot.sh 'hardware description' [query limit]}"
limit="${2:-300}"
config=configs/pilot.toml

uv run --locked --extra neural python -m search.cli --config "$config" index
for split in dev test; do
  uv run --locked --extra neural python -m search.cli --config "$config" benchmark \
    --split "$split" --limit "$limit" --hardware "$hardware" \
    --output "runs/pilot-$split.json"
done
