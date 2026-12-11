#!/bin/sh
set -eu
image="${1:-ecommerce-hybrid-search}"
docker run --rm -i --network none "$image" python - <<'PY'
import os
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.request import urlopen

import pyarrow as pa
import pyarrow.parquet as pq

from search.data import FIELDS

with TemporaryDirectory() as directory:
    root = Path(directory)
    catalog = root / "products.parquet"
    pq.write_table(pa.Table.from_pylist([
        {**dict.fromkeys(FIELDS), "product_title": "Blue bottle",
         "product_id": "test-item", "product_locale": "us"},
    ]), catalog)
    config = root / "smoke.toml"
    config.write_text(Path("configs/local.toml").read_text().replace(
        "data/raw/shopping_queries_dataset_products.parquet", str(catalog)
    ))
    with subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "search.api:app", "--port", "8000"],
        env={**os.environ, "SEARCH_CONFIG": str(config), "SEARCH_MODE": "bm25"},
    ) as server:
        try:
            for _ in range(60):
                if server.poll() is not None:
                    raise RuntimeError("Search process exited")
                try:
                    with urlopen("http://127.0.0.1:8000/readyz", timeout=1) as response:
                        assert response.status == 200
                    break
                except URLError:
                    time.sleep(0.25)
            else:
                raise RuntimeError("Search service failed to become ready")
            with urlopen("http://127.0.0.1:8000/search?q=blue", timeout=5) as response:
                assert b'"product_id":"test-item"' in response.read()
        finally:
            server.terminate()
PY
