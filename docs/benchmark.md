# Offline ESCI benchmark

## Scope and reproducibility

Amazon's pinned Parquet files passed their upstream SHA-256 checks. The protocol uses the US Small-version official query groups. Of 8,956 official test query IDs, 10 overlapped official train by ID or normalized query text. The eligible test pool contains 8,946 IDs and the development hash pool contains 4,163 IDs. The initial benchmark uses the same fixed 300-query test sample across variants. The final full-catalog run uses the whole eligible test pool.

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

## Full US catalog, all variants on Mac

This run measured all 12 variants on the same 300 test IDs against every US catalog product, from clean source commit `1fab3469b5c2589d3b2c75269d7af06436a379e7`. The 1.74 GiB exact index was built on the Mac GPU through Metal in 939 seconds, and inference ran on one CPU thread. BM25 quality matched the earlier full-catalog run exactly.

- Reranking was the main gain. Raw rerank reached NDCG@10 of 0.3075, +0.05515 [0.04034, 0.07091] over fusion and +0.05490 [0.03750, 0.07369] over BM25.
- Fusion raised candidate coverage from 36.68% to 48.87% but left NDCG@10 level with BM25: -0.00025 [-0.01763, 0.01672]. The small fusion gain in the 50,000-product pilot did not carry over.
- Dense retrieval alone trailed BM25 by 0.03658 [0.01175, 0.06167] NDCG@10.
- Unicode normalization changed no quality metric. Unit rewriting had no clear effect on NDCG@10.
- Raw rerank p95 latency was 632 ms, against 212 ms for BM25 and 268 ms for fusion.

Unjudged products receive zero gain, and only 30% of the raw rerank top 10 was judged.

300 test query IDs, 1,215,854 catalog IDs, 100.00% judged E/S pair catalog coverage.

### Quality at K = 5

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.0992 | 0.2753 | 0.2584 | 0.4629 | 0.3173 | 0.3668 |
| bm25/normalize | 0.0992 | 0.2753 | 0.2584 | 0.4629 | 0.3173 | 0.3668 |
| bm25/units | 0.1005 | 0.2787 | 0.2608 | 0.4641 | 0.3207 | 0.3674 |
| dense/raw | 0.0880 | 0.2440 | 0.2146 | 0.4064 | 0.2760 | 0.3690 |
| dense/normalize | 0.0880 | 0.2440 | 0.2146 | 0.4064 | 0.2760 | 0.3690 |
| dense/units | 0.0875 | 0.2427 | 0.2127 | 0.4056 | 0.2753 | 0.3689 |
| hybrid/raw | 0.1020 | 0.2940 | 0.2611 | 0.4589 | 0.3313 | 0.4887 |
| hybrid/normalize | 0.1020 | 0.2940 | 0.2611 | 0.4589 | 0.3313 | 0.4887 |
| hybrid/units | 0.1019 | 0.2933 | 0.2599 | 0.4567 | 0.3307 | 0.4897 |
| rerank/raw | 0.1200 | 0.3407 | 0.3252 | 0.5407 | 0.3820 | 0.4887 |
| rerank/normalize | 0.1200 | 0.3407 | 0.3252 | 0.5407 | 0.3820 | 0.4887 |
| rerank/units | 0.1205 | 0.3420 | 0.3265 | 0.5407 | 0.3833 | 0.4897 |

### Quality at K = 10

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.1559 | 0.2207 | 0.2526 | 0.4727 | 0.2573 | 0.3668 |
| bm25/normalize | 0.1559 | 0.2207 | 0.2526 | 0.4727 | 0.2573 | 0.3668 |
| bm25/units | 0.1565 | 0.2213 | 0.2538 | 0.4738 | 0.2580 | 0.3674 |
| dense/raw | 0.1413 | 0.2047 | 0.2160 | 0.4196 | 0.2270 | 0.3690 |
| dense/normalize | 0.1413 | 0.2047 | 0.2160 | 0.4196 | 0.2270 | 0.3690 |
| dense/units | 0.1409 | 0.2040 | 0.2147 | 0.4188 | 0.2267 | 0.3689 |
| hybrid/raw | 0.1601 | 0.2333 | 0.2523 | 0.4700 | 0.2660 | 0.4887 |
| hybrid/normalize | 0.1601 | 0.2333 | 0.2523 | 0.4700 | 0.2660 | 0.4887 |
| hybrid/units | 0.1606 | 0.2340 | 0.2519 | 0.4678 | 0.2667 | 0.4897 |
| rerank/raw | 0.1849 | 0.2687 | 0.3075 | 0.5485 | 0.3033 | 0.4887 |
| rerank/normalize | 0.1849 | 0.2687 | 0.3075 | 0.5485 | 0.3033 | 0.4887 |
| rerank/units | 0.1845 | 0.2683 | 0.3076 | 0.5485 | 0.3030 | 0.4897 |

### Quality at K = 20

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.2136 | 0.1585 | 0.2637 | 0.4782 | 0.1837 | 0.3668 |
| bm25/normalize | 0.2136 | 0.1585 | 0.2637 | 0.4782 | 0.1837 | 0.3668 |
| bm25/units | 0.2147 | 0.1592 | 0.2653 | 0.4793 | 0.1843 | 0.3674 |
| dense/raw | 0.2048 | 0.1507 | 0.2330 | 0.4248 | 0.1683 | 0.3690 |
| dense/normalize | 0.2048 | 0.1507 | 0.2330 | 0.4248 | 0.1683 | 0.3690 |
| dense/units | 0.2046 | 0.1505 | 0.2319 | 0.4241 | 0.1682 | 0.3689 |
| hybrid/raw | 0.2322 | 0.1740 | 0.2713 | 0.4758 | 0.1988 | 0.4887 |
| hybrid/normalize | 0.2322 | 0.1740 | 0.2713 | 0.4758 | 0.1988 | 0.4887 |
| hybrid/units | 0.2324 | 0.1742 | 0.2708 | 0.4736 | 0.1992 | 0.4897 |
| rerank/raw | 0.2322 | 0.1740 | 0.3032 | 0.5510 | 0.1988 | 0.4887 |
| rerank/normalize | 0.2322 | 0.1740 | 0.3032 | 0.5510 | 0.1988 | 0.4887 |
| rerank/units | 0.2324 | 0.1742 | 0.3040 | 0.5510 | 0.1992 | 0.4897 |

### Local single-stream performance

| Variant | p50 ms | p95 ms | p99 ms | QPS | Peak RSS MiB | Candidate count |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 12.63 | 211.81 | 240.05 | 20.69 | 5694.86 | 97.12 |
| bm25/normalize | 12.59 | 220.28 | 277.60 | 19.48 | 5506.47 | 97.12 |
| bm25/units | 12.67 | 214.75 | 245.46 | 20.38 | 4338.94 | 97.12 |
| dense/raw | 32.68 | 35.03 | 37.58 | 30.30 | 3766.23 | 100.00 |
| dense/normalize | 32.40 | 36.97 | 43.65 | 30.09 | 5524.84 | 100.00 |
| dense/units | 32.51 | 34.48 | 40.90 | 30.40 | 4726.97 | 100.00 |
| hybrid/raw | 47.61 | 267.61 | 345.74 | 11.12 | 5896.45 | 172.23 |
| hybrid/normalize | 46.41 | 261.60 | 316.41 | 11.52 | 6014.22 | 172.23 |
| hybrid/units | 46.19 | 265.84 | 331.69 | 11.41 | 6039.62 | 172.30 |
| rerank/raw | 409.55 | 632.46 | 860.02 | 2.31 | 6022.25 | 172.23 |
| rerank/normalize | 415.69 | 658.51 | 815.44 | 2.26 | 5931.06 | 172.23 |
| rerank/units | 396.56 | 615.87 | 732.00 | 2.38 | 5449.25 | 172.30 |

### Paired differences in NDCG@10

| Comparison | Mean delta | 95% confidence interval |
|---|---:|---:|
| bm25/normalize minus bm25/raw | +0.00000 | [+0.00000, +0.00000] |
| bm25/units minus bm25/raw | +0.00124 | [+0.00000, +0.00320] |
| dense/raw minus bm25/raw | -0.03658 | [-0.06167, -0.01175] |
| dense/normalize minus bm25/raw | -0.03658 | [-0.06167, -0.01175] |
| dense/normalize minus dense/raw | +0.00000 | [+0.00000, +0.00000] |
| dense/units minus bm25/raw | -0.03784 | [-0.06336, -0.01289] |
| dense/units minus dense/raw | -0.00125 | [-0.00327, +0.00000] |
| hybrid/raw minus bm25/raw | -0.00025 | [-0.01763, +0.01672] |
| hybrid/raw minus dense/raw | +0.03634 | [+0.01996, +0.05290] |
| hybrid/normalize minus bm25/raw | -0.00025 | [-0.01763, +0.01672] |
| hybrid/normalize minus dense/normalize | +0.03634 | [+0.01996, +0.05290] |
| hybrid/normalize minus hybrid/raw | +0.00000 | [+0.00000, +0.00000] |
| hybrid/units minus bm25/raw | -0.00064 | [-0.01821, +0.01644] |
| hybrid/units minus dense/units | +0.03720 | [+0.02053, +0.05370] |
| hybrid/units minus hybrid/raw | -0.00039 | [-0.00212, +0.00103] |
| rerank/raw minus bm25/raw | +0.05490 | [+0.03750, +0.07369] |
| rerank/raw minus hybrid/raw | +0.05515 | [+0.04034, +0.07091] |
| rerank/normalize minus bm25/raw | +0.05490 | [+0.03750, +0.07369] |
| rerank/normalize minus hybrid/normalize | +0.05515 | [+0.04034, +0.07091] |
| rerank/normalize minus rerank/raw | +0.00000 | [+0.00000, +0.00000] |
| rerank/units minus bm25/raw | +0.05500 | [+0.03697, +0.07383] |
| rerank/units minus hybrid/units | +0.05564 | [+0.04022, +0.07159] |
| rerank/units minus rerank/raw | +0.00010 | [-0.00214, +0.00196] |

## Full US catalog, full test set on Mac

This run measured all 12 variants on all 8,946 eligible test query IDs against every US catalog product, from clean source commit `7648f7f66a1f623498950f4e982e766ec46afab0`. It reused the index and configuration of the 300-query run, with inference on one CPU thread, and took 6 hours 26 minutes.

- Reranking remained the main gain. Raw rerank reached NDCG@10 of 0.3011, +0.05032 [0.04738, 0.05314] over fusion and +0.05158 [0.04818, 0.05480] over BM25. These intervals are about five times narrower than those of the 300-query run.
- Fusion raised candidate coverage from 37.41% to 47.62%, but its NDCG@10 change over BM25 of +0.00126 [-0.00172, 0.00414] is not distinguishable from zero.
- Dense retrieval alone trailed BM25 by 0.04351 [0.03909, 0.04803] NDCG@10.
- Unicode normalization changed no quality metric. Unit rewriting added +0.00051 [0.00014, 0.00092] NDCG@10 to reranking and had no clear effect on the other strategies.
- Every NDCG@10 estimate from the 300-query sample was within 0.011 of its full-pool value.

Other workloads shared the Mac late in this run, and the 15-minute load average was 82 when it finished. Quality metrics are unaffected, but latency here is less reliable than in the 300-query run, especially for the unit-rewrite fusion and rerank variants. Only 29% of the raw rerank top 10 was judged.

8,946 test query IDs, 1,215,854 catalog IDs, 100.00% judged E/S pair catalog coverage.

### Quality at K = 5

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.1025 | 0.2769 | 0.2591 | 0.4509 | 0.3178 | 0.3741 |
| bm25/normalize | 0.1025 | 0.2769 | 0.2591 | 0.4509 | 0.3178 | 0.3741 |
| bm25/units | 0.1025 | 0.2767 | 0.2591 | 0.4506 | 0.3176 | 0.3739 |
| dense/raw | 0.0845 | 0.2322 | 0.2107 | 0.3903 | 0.2589 | 0.3551 |
| dense/normalize | 0.0845 | 0.2322 | 0.2107 | 0.3903 | 0.2589 | 0.3551 |
| dense/units | 0.0845 | 0.2321 | 0.2105 | 0.3901 | 0.2588 | 0.3551 |
| hybrid/raw | 0.1029 | 0.2803 | 0.2582 | 0.4548 | 0.3154 | 0.4762 |
| hybrid/normalize | 0.1029 | 0.2803 | 0.2582 | 0.4548 | 0.3154 | 0.4762 |
| hybrid/units | 0.1029 | 0.2802 | 0.2581 | 0.4546 | 0.3154 | 0.4759 |
| rerank/raw | 0.1241 | 0.3370 | 0.3220 | 0.5398 | 0.3773 | 0.4762 |
| rerank/normalize | 0.1241 | 0.3370 | 0.3220 | 0.5398 | 0.3773 | 0.4762 |
| rerank/units | 0.1243 | 0.3374 | 0.3225 | 0.5402 | 0.3776 | 0.4759 |

### Quality at K = 10

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.1547 | 0.2191 | 0.2495 | 0.4618 | 0.2551 | 0.3741 |
| bm25/normalize | 0.1547 | 0.2191 | 0.2495 | 0.4618 | 0.2551 | 0.3741 |
| bm25/units | 0.1547 | 0.2190 | 0.2496 | 0.4614 | 0.2550 | 0.3739 |
| dense/raw | 0.1308 | 0.1868 | 0.2060 | 0.4035 | 0.2099 | 0.3551 |
| dense/normalize | 0.1308 | 0.1868 | 0.2060 | 0.4035 | 0.2099 | 0.3551 |
| dense/units | 0.1308 | 0.1868 | 0.2059 | 0.4033 | 0.2099 | 0.3551 |
| hybrid/raw | 0.1578 | 0.2246 | 0.2508 | 0.4665 | 0.2557 | 0.4762 |
| hybrid/normalize | 0.1578 | 0.2246 | 0.2508 | 0.4665 | 0.2557 | 0.4762 |
| hybrid/units | 0.1579 | 0.2246 | 0.2508 | 0.4662 | 0.2557 | 0.4759 |
| rerank/raw | 0.1822 | 0.2586 | 0.3011 | 0.5477 | 0.2943 | 0.4762 |
| rerank/normalize | 0.1822 | 0.2586 | 0.3011 | 0.5477 | 0.2943 | 0.4762 |
| rerank/units | 0.1824 | 0.2587 | 0.3016 | 0.5481 | 0.2944 | 0.4759 |

### Quality at K = 20

| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 0.2156 | 0.1602 | 0.2629 | 0.4665 | 0.1877 | 0.3741 |
| bm25/normalize | 0.2156 | 0.1602 | 0.2629 | 0.4665 | 0.1877 | 0.3741 |
| bm25/units | 0.2156 | 0.1601 | 0.2630 | 0.4662 | 0.1876 | 0.3739 |
| dense/raw | 0.1886 | 0.1399 | 0.2216 | 0.4090 | 0.1581 | 0.3551 |
| dense/normalize | 0.1886 | 0.1399 | 0.2216 | 0.4090 | 0.1581 | 0.3551 |
| dense/units | 0.1886 | 0.1398 | 0.2214 | 0.4088 | 0.1580 | 0.3551 |
| hybrid/raw | 0.2286 | 0.1687 | 0.2695 | 0.4720 | 0.1942 | 0.4762 |
| hybrid/normalize | 0.2286 | 0.1687 | 0.2695 | 0.4720 | 0.1942 | 0.4762 |
| hybrid/units | 0.2287 | 0.1688 | 0.2696 | 0.4717 | 0.1942 | 0.4759 |
| rerank/raw | 0.2286 | 0.1687 | 0.2997 | 0.5503 | 0.1942 | 0.4762 |
| rerank/normalize | 0.2286 | 0.1687 | 0.2997 | 0.5503 | 0.1942 | 0.4762 |
| rerank/units | 0.2287 | 0.1688 | 0.3001 | 0.5508 | 0.1942 | 0.4759 |

### Local single-stream performance

| Variant | p50 ms | p95 ms | p99 ms | QPS | Peak RSS MiB | Candidate count |
|---|---:|---:|---:|---:|---:|---:|
| bm25/raw | 13.29 | 234.55 | 313.32 | 18.47 | 3693.95 | 97.37 |
| bm25/normalize | 13.45 | 228.27 | 306.34 | 18.57 | 3980.66 | 97.37 |
| bm25/units | 12.54 | 216.38 | 275.33 | 20.30 | 4237.80 | 97.37 |
| dense/raw | 32.53 | 33.84 | 36.02 | 30.49 | 3695.91 | 100.00 |
| dense/normalize | 33.02 | 34.85 | 38.08 | 30.03 | 3805.45 | 100.00 |
| dense/units | 33.32 | 36.47 | 45.17 | 29.45 | 3653.88 | 100.00 |
| hybrid/raw | 47.89 | 275.60 | 406.15 | 10.89 | 4083.22 | 172.83 |
| hybrid/normalize | 62.45 | 388.59 | 764.12 | 7.92 | 5815.19 | 172.83 |
| hybrid/units | 56.80 | 346.57 | 622.13 | 8.77 | 3915.98 | 172.84 |
| rerank/raw | 483.97 | 993.46 | 1529.56 | 1.80 | 3998.22 | 172.83 |
| rerank/normalize | 466.41 | 919.63 | 1258.68 | 1.88 | 4046.98 | 172.83 |
| rerank/units | 545.37 | 2234.79 | 4822.70 | 1.19 | 4108.16 | 172.84 |

### Paired differences in NDCG@10

| Comparison | Mean delta | 95% confidence interval |
|---|---:|---:|
| bm25/normalize minus bm25/raw | +0.00000 | [+0.00000, +0.00000] |
| bm25/units minus bm25/raw | +0.00003 | [-0.00025, +0.00032] |
| dense/raw minus bm25/raw | -0.04351 | [-0.04803, -0.03909] |
| dense/normalize minus bm25/raw | -0.04351 | [-0.04803, -0.03909] |
| dense/normalize minus dense/raw | +0.00000 | [+0.00000, +0.00000] |
| dense/units minus bm25/raw | -0.04362 | [-0.04818, -0.03919] |
| dense/units minus dense/raw | -0.00011 | [-0.00034, +0.00012] |
| hybrid/raw minus bm25/raw | +0.00126 | [-0.00172, +0.00414] |
| hybrid/raw minus dense/raw | +0.04477 | [+0.04166, +0.04791] |
| hybrid/normalize minus bm25/raw | +0.00126 | [-0.00172, +0.00414] |
| hybrid/normalize minus dense/normalize | +0.04477 | [+0.04166, +0.04791] |
| hybrid/normalize minus hybrid/raw | +0.00000 | [+0.00000, +0.00000] |
| hybrid/units minus bm25/raw | +0.00124 | [-0.00176, +0.00411] |
| hybrid/units minus dense/units | +0.04486 | [+0.04177, +0.04802] |
| hybrid/units minus hybrid/raw | -0.00002 | [-0.00025, +0.00020] |
| rerank/raw minus bm25/raw | +0.05158 | [+0.04818, +0.05480] |
| rerank/raw minus hybrid/raw | +0.05032 | [+0.04738, +0.05314] |
| rerank/normalize minus bm25/raw | +0.05158 | [+0.04818, +0.05480] |
| rerank/normalize minus hybrid/normalize | +0.05032 | [+0.04738, +0.05314] |
| rerank/normalize minus rerank/raw | +0.00000 | [+0.00000, +0.00000] |
| rerank/units minus bm25/raw | +0.05209 | [+0.04864, +0.05530] |
| rerank/units minus hybrid/units | +0.05085 | [+0.04792, +0.05363] |
| rerank/units minus rerank/raw | +0.00051 | [+0.00014, +0.00092] |

## Reproducing the full run

```sh
uv run --locked --extra neural python -m search.cli index --device mps
uv run --locked --extra neural python -m search.cli benchmark \
  --split test --limit 300 --hardware 'MacBook Pro M3 Pro, 18 GB RAM' \
  --output runs/full-test.json
```

The benchmark saves each finished variant to `<output>.partial` and resumes when rerun with the same source, inputs, configuration and hardware label.

No results in this report come from Kaggle. Two earlier attempts ended without retained metrics: one failed in environment setup, and one was cancelled near its 3,200-second cap with 10 of 12 variants measured. The two-stage route below has not completed on Kaggle. An optional Kaggle route uses two private kernels so that GPU time covers only the index build. Stage both from the same clean commit and submit the second after the first completes:

```sh
python scripts/stage_kaggle.py index OWNER runs/kaggle-index
kaggle kernels push -p runs/kaggle-index --accelerator NvidiaTeslaT4 --timeout 1800
python scripts/stage_kaggle.py benchmark OWNER runs/kaggle-benchmark
kaggle kernels push -p runs/kaggle-benchmark --timeout 10800
```

The index kernel builds on one T4 and keeps `catalog.faiss` and its manifest as kernel output. The benchmark kernel mounts that output, verifies it against the manifest and measures all 12 variants on a CPU session. Its log also carries the aggregate metrics for each finished variant.

Omit `--limit 300` for the whole audited test pool, as in the full test set run written to `runs/full-test-all.json`. Use the default `index` command for a CPU build. Hosted CI is configured. Local offline tests, the Docker image build, the synthetic container HTTP check and the pinned neural-model smoke tests passed.
