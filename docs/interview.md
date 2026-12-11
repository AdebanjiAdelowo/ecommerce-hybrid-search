# Interview notes

- **Why hybrid?** Sparse retrieval retains exact model names and vocabulary. Dense retrieval can match paraphrases and synonyms. RRF combines ranks without calibrating scores across retrieval models.
- **What can reranking fix?** It can reorder the first 20 fused candidates using joint query-product attention. The pre-rerank candidate coverage quantifies the first-stage ceiling for relevant products.
- **How did you avoid leakage?** Index independent catalog fields, audit official query IDs and normalized strings across splits, hold out development query groups from official train, and freeze the run before opening test metrics.
- **Why is measured precision low?** Catalog retrieval returns many products outside the ESCI judgment pool. Use judged rate and relevant catalog coverage alongside quality.
- **What would change at higher scale?** Measure exact search on target hardware first, then compare ANN recall and latency against the exact index. Use isolated load tests before increasing concurrency.

## Evidence-backed CV bullets

- Implemented an offline product search engine with inverted BM25, 384-dimensional FAISS retrieval, reciprocal rank fusion and MiniLM cross-encoder reranking, served through FastAPI.
- Built an ESCI evaluation harness with official split auditing, query-understanding ablations, paired bootstrap intervals, latency percentiles, throughput and process peak-memory measurement.
- Packaged a single-worker search service in Docker with health and readiness endpoints, bounded inference concurrency and deterministic CPU tests.
- Benchmarked four search strategies on a 50,000-product ESCI pilot and BM25 on 1,215,854 US catalog products, auditing the official split and measuring relevance alongside latency and memory.
