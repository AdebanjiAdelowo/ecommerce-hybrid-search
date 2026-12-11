#!/bin/sh
set -eu
dest="${1:-data/raw}"
revision=7916cdf6ab75a462e77f20ab40428a10923998d5
mkdir -p "$dest"
for asset in examples products; do
  file="shopping_queries_dataset_${asset}.parquet"
  curl -fL --retry 2 -o "$dest/$file.partial" "https://media.githubusercontent.com/media/amazon-science/esci-data/$revision/shopping_queries_dataset/$file"
  mv "$dest/$file.partial" "$dest/$file"
done
