# Evaluation protocol and limitations

## Dataset and isolation

Use Amazon ESCI's official Small subset for the US locale. Join judgments to catalog IDs only in the evaluator. Build both retrievers from the product table, independently of examples and labels. Score the same query IDs for every system. The development set takes approximately one fifth of official train using a Unicode-normalized, casefolded and tokenized query hash. The official test eligibility audit checks query ID and the normalized group against all US train examples, including Large-only examples. Query limits take a deterministic hash prefix of eligible IDs. Pilot catalog limits take a separate hash prefix of product IDs and retain every selected query's full judgment denominator.

The pipeline performs no ESCI fine-tuning, synonym mining or label-aware candidate injection. Public pretrained data can contain web-derived text or analogous queries. Upstream models do not provide enough provenance for a complete overlap audit. The split audit catches duplicate IDs and normalized text, with semantic paraphrases outside its scope.

## Comparisons

- BM25 uses an inverted index with `k1=1.2`, `b=0.75` and unique query terms. Its tokenizer always performs Unicode normalization and casefolding, so the raw-to-normalize lexical contrast serves as a control.
- Dense retrieval uses [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), L2-normalized 384-dimensional embeddings and FAISS exact inner product. Both first stages index title, brand and color. The sparse route returns only lexical matches.
- RRF sums reciprocal ranks with constant 60 over up to 100 results from each retriever. The union can contain up to 200 IDs. Ties use catalog ID order in BM25 and RRF.
- The [MS MARCO MiniLM cross-encoder](https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2) scores the top 20 fused pairs with title, brand, color, bullet and description, truncated to 256 tokens. Remaining items keep their fused order. Logits are ranking scores.
- The query ablation uses the original query, NFKC + casefold + whitespace collapse, and that normalization plus deterministic English unit rewriting. Rules cover inches, pounds and ounces. They can misread shorthand and lack contextual disambiguation.

## Metrics

Recall, Precision and MRR use Exact and Substitute as binary positives. NDCG uses linear ESCI gains E/S/C/I = 1/0.1/0.01/0. Metrics are macro-averaged at 5, 10 and 20. Precision and judged rate divide by K even when fewer results are returned. Zero-positive queries contribute zero binary recall and MRR. Queries with zero ideal DCG contribute zero NDCG. Candidate coverage is the fraction of judged E/S products present before reranking, candidate hit rate is the fraction of queries with at least one such candidate, and candidate count reports the cost of the union. Catalog coverage is the micro fraction of judged E/S pairs whose product is in the indexed catalog.

ESCI supplies pooled judgments for a small fraction of each catalog. Unknown items receive zero metric gain and lowering of measured precision or NDCG may reflect missing judgments. Judged rate helps identify that issue. Recall and coverage use available relevant labels as their denominators. Rerank cannot add candidates. Report the two settings distinctly when comparing against ESCI's official candidate-list ranking protocol.

Paired percentile intervals use 2,000 query-pair resamples with seed 2026 on aligned query IDs and report treatment minus baseline. Intervals are pointwise and exploratory. Closely related queries can be correlated and the intervals cover query sampling variation under the empirical test or pilot distribution. They omit uncertainty from judgment incompleteness, hardware runs and catalog sampling.

Timing uses warmed, single-stream in-process wall time with five warm-up requests per variant. Throughput is the reciprocal of mean search time under that workload. Peak RSS is process high-water memory including data, model and index initialization, measured from a separate process per variant. Measurements exclude HTTP, concurrent traffic, cold startup and indexing. IndexFlatIP is linear in catalog size, and the Python posting lists and in-memory catalog also scale with corpus size. The service assumes an immutable catalog, English search text, and a single worker. Relevance to negation, compatibility, variants and measurements is limited by model training, short product fields and truncation. Stock, pricing, personalization and business rules are outside this dataset and implementation.
