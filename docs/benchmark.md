# Offline ESCI benchmark

## Scope and reproducibility

Amazon's pinned Parquet files passed their upstream SHA-256 checks. The protocol uses the US Small-version official query groups. Of 8,956 official test query IDs, 10 overlapped official train by ID or normalized query text. The eligible test pool contains 8,946 IDs and the development hash pool contains 4,163 IDs. The initial benchmark uses the same fixed 300-query test sample across variants.

Measurements use a MacBook Pro M3 Pro with 18 GB RAM, one CPU inference thread, and five warm-up requests per variant. Quality uses the available ESCI judgments, so unknown catalog results contribute zero gain. Paired 95% percentile bootstrap intervals use 2,000 replicates. The [methodology](methodology.md) defines metrics, confounds, and the difference between catalog retrieval and the published candidate-list task.

## 50,000-product CPU pilot

The pilot used 300 deterministic dev IDs and 300 held-out test IDs. It contained 4.38% and 4.54% of judged E/S pairs in the corresponding splits. Full judgments remained in the metric denominators. The limited catalog is a pipeline and resource pilot.

| Raw query variant | Dev NDCG@10 | Test NDCG@10 | Test Recall@10 | Test candidate coverage | Test p95 ms |
|---|---:|---:|---:|---:|---:|
| BM25 | 0.0320 | 0.0392 | 0.0192 | 0.0270 | 3.92 |
| Dense | 0.0338 | 0.0420 | 0.0213 | 0.0304 | 6.30 |
| Fusion | 0.0356 | 0.0426 | 0.0218 | 0.0332 | 11.28 |
| Rerank | 0.0391 | 0.0481 | 0.0233 | 0.0332 | 462.13 |

The paired held-out NDCG@10 difference was +0.00339 [0.00006, 0.00691] for fusion over BM25 and +0.00552 [0.00152, 0.00974] for rerank over fusion. The dev rerank contrast was +0.00352 [−0.00002, 0.00740]. Unicode normalization and the unit rewrite each left held-out rerank NDCG@10 unchanged.

The local manifests `runs/pilot-dev.json` and `runs/pilot-test.json` record all 12 variants, cutoffs, quality intervals and system metrics. Generate the tables with `python scripts/report.py runs/pilot-test.json`. Both runs recorded clean source commit `bd099488af7559c21139f83a724485cfee91a6af` with a CPU-built pilot index.

## Full US catalog

The full index and held-out benchmark are in progress. The reproducible commands from the repository root are:

```sh
uv run --locked --extra neural python -m search.cli index --device mps
uv run --locked --extra neural python -m search.cli benchmark \
  --split test --limit 300 --hardware 'MacBook Pro M3 Pro, 18 GB RAM' \
  --output runs/full-test.json
```

Omit `--limit 300` for the whole audited test pool. Use the default `index` command for a CPU build. Hosted CI is configured. Local offline tests, the Docker image build, the synthetic container HTTP check and the pinned neural-model smoke tests passed.
