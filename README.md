# E-commerce Hybrid Search

Catalog-wide product retrieval and reranking for Amazon's Shopping Queries Dataset (ESCI), with a FastAPI service and reproducible offline evaluation. The initial benchmark scope is US English.

```mermaid
flowchart LR
    Catalog[Product Parquet] --> Text[Title, brand, color]
    Text --> BM25[Inverted BM25 index]
    Text --> Encoder[MiniLM embedding encoder]
    Encoder --> FAISS[FAISS exact cosine index]
    Query[API or evaluation query] --> Understand[Raw, Unicode normalization, or unit rewrite]
    Understand --> BM25
    Understand --> FAISS
    BM25 --> RRF[Reciprocal rank fusion]
    FAISS --> RRF
    RRF --> Cross[Cross-encoder reranks first 20]
    Catalog --> Cross
    Understand --> Cross
    Cross --> Results[Product IDs and titles]
    Results --> Metrics[Offline quality and timing]
    Qrels[Official ESCI judgments] --> Metrics
```

## Run locally

Use Python 3.12 and the checked-in uv lockfile. Allow about 1.08 GiB for the two upstream Parquet files and roughly 180 MB for the neural weights. Keep the model cache, dataset, index and raw experiment output outside Git. To use a shared copy of the dataset, set the paths in the TOML config.

```sh
uv sync --locked --extra neural
sh scripts/fetch-esci.sh
uv run --locked --extra neural python -m search.cli --config configs/pilot.toml index
uv run --locked --extra neural python -m search.cli --config configs/pilot.toml benchmark \
  --split dev --limit 300 --hardware 'Apple M3 Pro, 18 GB RAM' --output runs/pilot-dev.json
```

The pilot selects 50,000 products by stable product-ID hash. The full catalog config is `configs/local.toml`. Complete development evaluation uses `--split dev` with no limit. After freezing settings, use `--split test` with no limit. To run BM25 alone, omit the neural extra, skip indexing and add `--modes bm25` to the benchmark.

Run the predeclared dev and held-out pilot in sequence with `sh scripts/run-pilot.sh "MacBook Pro M3 Pro, 18 GB RAM" 300`. For faster local index construction, pass `index --device mps` on a Mac with Metal available. The index metadata records its build device, and inference follows the TOML `device` setting. The locked macOS stack uses one CPU thread for neural inference.

```sh
SEARCH_CONFIG=configs/pilot.toml SEARCH_MODE=rerank \
  uv run --locked --extra neural uvicorn search.api:app --limit-concurrency 16 --no-access-log
curl 'http://127.0.0.1:8000/search?q=insulated+bottle&k=10'
```

`GET /healthz` checks liveness. `GET /readyz` reports the loaded mode. The service validates query length and result depth and returns HTTP 503 with `Retry-After` when the inference slot is occupied. Search modes are `bm25`, `dense`, `hybrid` and `rerank`. Set `SEARCH_UNDERSTANDING` to `raw`, `normalize` or `units`.

## Container and tests

```sh
docker build -t ecommerce-hybrid-search .
docker run --rm -p 127.0.0.1:8000:8000 \
  -v "$PWD/data:/app/data:ro" ecommerce-hybrid-search
uv run --offline --locked --no-sync ruff check search tests
uv run --offline --locked --no-sync python -m pytest -q
```

For a neural container, build with `--build-arg NEURAL=1`, mount the matching index directory at `/app/runs`, and set the service mode and config. With a prepopulated Hugging Face cache, mount it read-only and set `HF_HOME` and `HF_HUB_OFFLINE=1` for offline startup. Treat the FAISS index and its manifest as trusted deployment artifacts.

## Evidence and sources

- [Benchmark report](docs/benchmark.md)
- [Protocol and limitations](docs/methodology.md)
- [Milestones](docs/plan.md)
- [Interview notes and CV bullets](docs/interview.md)
- [Amazon ESCI release](https://github.com/amazon-science/esci-data), [license](https://github.com/amazon-science/esci-data/blob/main/LICENSE), and [dataset paper](https://arxiv.org/abs/2206.06588)
