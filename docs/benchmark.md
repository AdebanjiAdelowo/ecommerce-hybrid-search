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

## Held-out pilot detail

300 test query IDs, 50,000 catalog IDs, 4.54% judged E/S pair catalog coverage.

### Quality at K = 5

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.0159 | 0.0573 | 0.0513 | 0.1602 | 0.0667 | 0.0270 |
| bm25/normalize | 0.0159 | 0.0573 | 0.0513 | 0.1602 | 0.0667 | 0.0270 |
| bm25/units | 0.0159 | 0.0573 | 0.0513 | 0.1602 | 0.0667 | 0.0270 |
| dense/raw | 0.0164 | 0.0540 | 0.0513 | 0.1533 | 0.0620 | 0.0304 |
| dense/normalize | 0.0164 | 0.0540 | 0.0513 | 0.1533 | 0.0620 | 0.0304 |
| dense/units | 0.0164 | 0.0540 | 0.0513 | 0.1533 | 0.0620 | 0.0304 |
| hybrid/raw | 0.0184 | 0.0627 | 0.0565 | 0.1715 | 0.0727 | 0.0332 |
| hybrid/normalize | 0.0184 | 0.0627 | 0.0565 | 0.1715 | 0.0727 | 0.0332 |
| hybrid/units | 0.0184 | 0.0627 | 0.0565 | 0.1715 | 0.0727 | 0.0332 |
| rerank/raw | 0.0206 | 0.0693 | 0.0652 | 0.1973 | 0.0813 | 0.0332 |
| rerank/normalize | 0.0206 | 0.0693 | 0.0652 | 0.1973 | 0.0813 | 0.0332 |
| rerank/units | 0.0206 | 0.0693 | 0.0652 | 0.1973 | 0.0813 | 0.0332 |

### Quality at K = 10

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.0192 | 0.0347 | 0.0392 | 0.1626 | 0.0403 | 0.0270 |
| bm25/normalize | 0.0192 | 0.0347 | 0.0392 | 0.1626 | 0.0403 | 0.0270 |
| bm25/units | 0.0192 | 0.0347 | 0.0392 | 0.1626 | 0.0403 | 0.0270 |
| dense/raw | 0.0213 | 0.0370 | 0.0420 | 0.1621 | 0.0420 | 0.0304 |
| dense/normalize | 0.0213 | 0.0370 | 0.0420 | 0.1621 | 0.0420 | 0.0304 |
| dense/units | 0.0213 | 0.0370 | 0.0420 | 0.1621 | 0.0420 | 0.0304 |
| hybrid/raw | 0.0218 | 0.0373 | 0.0426 | 0.1765 | 0.0440 | 0.0332 |
| hybrid/normalize | 0.0218 | 0.0373 | 0.0426 | 0.1765 | 0.0440 | 0.0332 |
| hybrid/units | 0.0218 | 0.0373 | 0.0426 | 0.1765 | 0.0440 | 0.0332 |
| rerank/raw | 0.0233 | 0.0397 | 0.0481 | 0.2003 | 0.0467 | 0.0332 |
| rerank/normalize | 0.0233 | 0.0397 | 0.0481 | 0.2003 | 0.0467 | 0.0332 |
| rerank/units | 0.0233 | 0.0397 | 0.0481 | 0.2003 | 0.0467 | 0.0332 |

### Quality at K = 20

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.0216 | 0.0190 | 0.0340 | 0.1649 | 0.0220 | 0.0270 |
| bm25/normalize | 0.0216 | 0.0190 | 0.0340 | 0.1649 | 0.0220 | 0.0270 |
| bm25/units | 0.0216 | 0.0190 | 0.0340 | 0.1649 | 0.0220 | 0.0270 |
| dense/raw | 0.0241 | 0.0208 | 0.0373 | 0.1639 | 0.0237 | 0.0304 |
| dense/normalize | 0.0241 | 0.0208 | 0.0373 | 0.1639 | 0.0237 | 0.0304 |
| dense/units | 0.0241 | 0.0208 | 0.0373 | 0.1639 | 0.0237 | 0.0304 |
| hybrid/raw | 0.0245 | 0.0208 | 0.0379 | 0.1785 | 0.0243 | 0.0332 |
| hybrid/normalize | 0.0245 | 0.0208 | 0.0379 | 0.1785 | 0.0243 | 0.0332 |
| hybrid/units | 0.0245 | 0.0208 | 0.0379 | 0.1785 | 0.0243 | 0.0332 |
| rerank/raw | 0.0245 | 0.0208 | 0.0415 | 0.2014 | 0.0243 | 0.0332 |
| rerank/normalize | 0.0245 | 0.0208 | 0.0415 | 0.2014 | 0.0243 | 0.0332 |
| rerank/units | 0.0245 | 0.0208 | 0.0415 | 0.2014 | 0.0243 | 0.0332 |

### Local single-stream performance

| Variant | p50 ms | p95 ms | p99 ms | QPS | Peak RSS MiB | Candidate count |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.38 | 3.92 | 4.77 | 969.70 | 1567.80 | 91.14 |
| bm25/normalize | 0.38 | 3.74 | 4.46 | 1001.95 | 1481.72 | 91.14 |
| bm25/units | 0.38 | 3.75 | 4.34 | 1013.73 | 1610.98 | 91.14 |
| dense/raw | 5.53 | 6.30 | 7.27 | 178.45 | 1553.88 | 100.00 |
| dense/normalize | 5.94 | 7.15 | 11.87 | 162.77 | 1597.39 | 100.00 |
| dense/units | 5.79 | 6.91 | 7.74 | 168.83 | 1570.41 | 100.00 |
| hybrid/raw | 6.37 | 11.28 | 12.65 | 136.68 | 1873.16 | 165.87 |
| hybrid/normalize | 7.36 | 13.46 | 22.58 | 119.93 | 1822.42 | 165.87 |
| hybrid/units | 6.72 | 11.54 | 14.46 | 133.82 | 1635.22 | 165.89 |
| rerank/raw | 377.44 | 462.13 | 498.29 | 2.62 | 1769.64 | 165.87 |
| rerank/normalize | 391.02 | 518.03 | 589.31 | 2.48 | 1591.73 | 165.87 |
| rerank/units | 384.14 | 467.32 | 571.48 | 2.56 | 1214.58 | 165.89 |

### Paired differences in NDCG@10

| Comparison | Mean delta | 95% confidence interval |
|---|---:|---:|
| bm25/normalize minus bm25/raw | +0.00000 | [+0.00000, +0.00000] |
| bm25/units minus bm25/raw | +0.00000 | [+0.00000, +0.00000] |
| dense/raw minus bm25/raw | +0.00283 | [-0.00341, +0.00933] |
| dense/normalize minus bm25/raw | +0.00283 | [-0.00341, +0.00933] |
| dense/normalize minus dense/raw | +0.00000 | [+0.00000, +0.00000] |
| dense/units minus bm25/raw | +0.00283 | [-0.00341, +0.00933] |
| dense/units minus dense/raw | +0.00000 | [+0.00000, +0.00000] |
| hybrid/raw minus bm25/raw | +0.00339 | [+0.00006, +0.00691] |
| hybrid/raw minus dense/raw | +0.00056 | [-0.00419, +0.00486] |
| hybrid/normalize minus bm25/raw | +0.00339 | [+0.00006, +0.00691] |
| hybrid/normalize minus dense/normalize | +0.00056 | [-0.00419, +0.00486] |
| hybrid/normalize minus hybrid/raw | +0.00000 | [+0.00000, +0.00000] |
| hybrid/units minus bm25/raw | +0.00339 | [+0.00006, +0.00691] |
| hybrid/units minus dense/units | +0.00056 | [-0.00419, +0.00486] |
| hybrid/units minus hybrid/raw | +0.00000 | [+0.00000, +0.00000] |
| rerank/raw minus bm25/raw | +0.00891 | [+0.00358, +0.01472] |
| rerank/raw minus hybrid/raw | +0.00552 | [+0.00152, +0.00974] |
| rerank/normalize minus bm25/raw | +0.00891 | [+0.00358, +0.01472] |
| rerank/normalize minus hybrid/normalize | +0.00552 | [+0.00152, +0.00974] |
| rerank/normalize minus rerank/raw | +0.00000 | [+0.00000, +0.00000] |
| rerank/units minus bm25/raw | +0.00891 | [+0.00358, +0.01472] |
| rerank/units minus hybrid/units | +0.00552 | [+0.00152, +0.00974] |
| rerank/units minus rerank/raw | +0.00000 | [+0.00000, +0.00000] |

## Full US catalog on Mac CPU

The BM25 run used the same 300 test IDs as the held-out pilot and every US catalog product. All judged E/S pairs in the sample were represented. Raw BM25 reached NDCG@10 of 0.2526 and candidate coverage of 36.68%. Unit rewriting shifted NDCG@10 by +0.00124, with a paired 95% interval of [0.00000, 0.00320]. Timing varied substantially between two lexically equivalent variants on the shared machine, so the latency table describes observed runs.

300 test query IDs, 1,215,854 catalog IDs, 100.00% judged E/S pair catalog coverage.

### Quality at K = 5

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.0992 | 0.2753 | 0.2584 | 0.4629 | 0.3173 | 0.3668 |
| bm25/normalize | 0.0992 | 0.2753 | 0.2584 | 0.4629 | 0.3173 | 0.3668 |
| bm25/units | 0.1005 | 0.2787 | 0.2608 | 0.4641 | 0.3207 | 0.3674 |

### Quality at K = 10

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.1559 | 0.2207 | 0.2526 | 0.4727 | 0.2573 | 0.3668 |
| bm25/normalize | 0.1559 | 0.2207 | 0.2526 | 0.4727 | 0.2573 | 0.3668 |
| bm25/units | 0.1565 | 0.2213 | 0.2538 | 0.4738 | 0.2580 | 0.3674 |

### Quality at K = 20

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.2136 | 0.1585 | 0.2637 | 0.4782 | 0.1837 | 0.3668 |
| bm25/normalize | 0.2136 | 0.1585 | 0.2637 | 0.4782 | 0.1837 | 0.3668 |
| bm25/units | 0.2147 | 0.1592 | 0.2653 | 0.4793 | 0.1843 | 0.3674 |

### Local single-stream performance

| Variant | p50 ms | p95 ms | p99 ms | QPS | Peak RSS MiB | Candidate count |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 91.81 | 743.46 | 1141.16 | 4.87 | 3043.47 | 97.12 |
| bm25/normalize | 16.41 | 318.02 | 420.80 | 13.52 | 3573.42 | 97.12 |
| bm25/units | 16.28 | 301.90 | 347.31 | 14.62 | 3986.66 | 97.12 |

### Paired differences in NDCG@10

| Comparison | Mean delta | 95% confidence interval |
|---|---:|---:|
| bm25/normalize minus bm25/raw | +0.00000 | [+0.00000, +0.00000] |
| bm25/units minus bm25/raw | +0.00124 | [+0.00000, +0.00320] |

## Full-catalog neural run

The catalog contains 1,215,854 US products. The Metal vector build stopped when disk availability fell to 971 MiB. An exact 384-dimensional float32 index for that catalog needs 1.74 GiB for vectors alone. The first private Kaggle attempt stopped during environment setup because the T4 image runs Python 3.13. The second attempt, from source commit `317eed5b241f54361d7e92d293f3b146068f376a`, built the full index by about 940 seconds and was cancelled near its 3,200-second cap. It had measured 10 of 12 variants, and the one completed rerank variant took about 635 seconds. That version wrote results only at the end, so neither metrics nor the index were retained, and this report contains no full-catalog neural results.

The benchmark now saves each finished variant to `<output>.partial` and resumes when rerun with the same source, inputs, configuration and hardware label. The local equivalent commands from the repository root are:

```sh
uv run --locked --extra neural python -m search.cli index --device mps
uv run --locked --extra neural python -m search.cli benchmark \
  --split test --limit 300 --hardware 'MacBook Pro M3 Pro, 18 GB RAM' \
  --output runs/full-test.json
```

The Kaggle variant uses two private kernels so that GPU time covers only the index build. Stage both from the same clean commit and submit the second after the first completes:

```sh
python scripts/stage_kaggle.py index OWNER runs/kaggle-index
kaggle kernels push -p runs/kaggle-index --accelerator NvidiaTeslaT4 --timeout 1800
python scripts/stage_kaggle.py benchmark OWNER runs/kaggle-benchmark
kaggle kernels push -p runs/kaggle-benchmark --timeout 10800
```

The index kernel builds on one T4 and keeps `catalog.faiss` and its manifest as kernel output. The benchmark kernel mounts that output, verifies it against the manifest and measures all 12 variants on a CPU session. Its log also carries the aggregate metrics for each finished variant.

Omit `--limit 300` for the whole audited test pool. Use the default `index` command for a CPU build. Hosted CI is configured. Local offline tests, the Docker image build, the synthetic container HTTP check and the pinned neural-model smoke tests passed.
