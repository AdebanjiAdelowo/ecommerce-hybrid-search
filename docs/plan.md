# Study design

Amazon publishes ESCI under Apache-2.0. The project uses its original examples and product Parquet files, cites Reddy et al. (2022), and keeps upstream assets and derived data out of Git.

- [Amazon release and schema](https://github.com/amazon-science/esci-data)
- [Upstream license](https://github.com/amazon-science/esci-data/blob/main/LICENSE)
- [Dataset paper](https://arxiv.org/abs/2206.06588)

The scope is US English, official Small-version query groups and catalog-wide retrieval. The corpus comes from the independent US product table. The development split is drawn from official train with a stable normalized query hash. Official train and test are audited for overlap by ID and normalized query, and contaminated test groups are excluded explicitly. Configuration is frozen on dev before test. All models are public pretrained checkpoints without ESCI tuning.

| Component | Acceptance gate |
|---|---|
| Data and retrieval | Synthetic Parquet verifies official split handling, catalog isolation, deterministic BM25/RRF, vector indexing and rerank behavior |
| Evaluation | Known-answer metric tests, paired query bootstrap, reproducible manifests and systems measurements |
| Serving | API contract tests, CPU-only CI and container smoke test |
| ESCI results | Asset hashes, measured benchmark, split audit, and explicit judgment and hardware caveats |

## Run sequence

1. A 50,000-product CPU pilot on 300 deterministic dev query IDs and the same-sized held-out test sample. Model revisions, depths, variants, thresholds and hash rules stay fixed across splits. The main contrast is rerank versus hybrid on NDCG@10, and the other retrieval and query variants are exploratory contrasts.
2. All US catalog products on the same 300 test IDs, with vectors built on the Mac GPU through Metal and inference on CPU.
3. All US catalog products on the whole eligible test pool of 8,946 query IDs.
