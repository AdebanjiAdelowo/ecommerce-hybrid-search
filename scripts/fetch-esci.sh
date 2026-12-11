#!/bin/sh
set -eu
dest="${1:-data/raw}"
revision=7916cdf6ab75a462e77f20ab40428a10923998d5
mkdir -p "$dest"

fetch() {
  file="shopping_queries_dataset_${1}.parquet"
  expected="$2"
  target="$dest/$file"
  partial="$target.partial"
  if [ -f "$target" ]; then
    printf '%s  %s\n' "$expected" "$target" | shasum -a 256 -c -
    return
  fi
  if ! [ -f "$partial" ] || ! printf '%s  %s\n' "$expected" "$partial" | shasum -a 256 -c - >/dev/null; then
    curl -fL --retry 2 -C - -o "$partial" "https://media.githubusercontent.com/media/amazon-science/esci-data/$revision/shopping_queries_dataset/$file"
  fi
  printf '%s  %s\n' "$expected" "$partial" | shasum -a 256 -c -
  mv "$partial" "$target"
}

fetch examples 4a735b693b4a424a6fc67f5be6e4c811495c488bbf66d02a602d308b2744263a
fetch products 25124442d064d64b26f74082d6fa09438d679efc0c183cf28d19064a2b65a265
