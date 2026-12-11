# Implementation plan

Amazon publishes ESCI under Apache-2.0. Use its original examples and product Parquet files and cite Reddy et al. (2022). Keep upstream assets and derived data out of Git.

- [Amazon release and schema](https://github.com/amazon-science/esci-data)
- [Upstream license](https://github.com/amazon-science/esci-data/blob/main/LICENSE)
- [Dataset paper](https://arxiv.org/abs/2206.06588)

Initial scope is US English, official Small-version query groups and catalog-wide retrieval. Build the corpus from the independent US product table. Select dev from official train using a stable normalized query hash. Audit official train/test overlap by ID and normalized query and exclude contaminated test groups explicitly. Freeze configuration on dev before test. Use public pretrained models without ESCI tuning.

| Milestone | Acceptance gate |
|---|---|
| Data and retrieval | Synthetic Parquet verifies official split handling, catalog isolation, deterministic BM25/RRF, vector indexing and rerank behavior |
| Evaluation | Known-answer metric tests, paired query bootstrap, reproducible manifests and systems measurements |
| Serving | API contract tests, CPU-only CI and container smoke test |
| ESCI results | Asset hashes, measured benchmark, split audit, and explicit judgment and hardware caveats |

Budget CPU first. Start with a bounded query pilot and time the index and reranker before scaling. A Kaggle T4 run is conditional on CPU timing, with at most 120 GPU minutes including setup and retries. The 1.03 GiB products and 48.9 MiB examples downloads were approved. Initial working estimate is 4 GB disk and up to 6 GB process RAM. Initial host inspection showed 19 GiB available disk and 34% system-wide memory free.

## Initial run specification

Use a 50,000-product CPU pilot on 300 deterministic dev query IDs and the same-sized held-out test sample. Keep all model revisions, depths, variants, thresholds and hash rules fixed across splits. The main contrast is rerank versus hybrid on NDCG@10. Compare the other retrieval and query variants as exploratory contrasts.

After the pilot, use all US catalog products and the same fixed official-test query sample for an initial full-catalog comparison. Build vectors on the Mac GPU if Metal is available and the catalog build fits current resources. Measure inference on CPU for both corpus sizes. Preserve the full audited test command for a larger follow-up.
