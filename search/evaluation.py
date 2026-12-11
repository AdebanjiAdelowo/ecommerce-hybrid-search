"""Query-level quality metrics, paired intervals and single-stream timing."""

import math
import resource
import sys
import time

import numpy as np

from search.data import GAINS


def quality(ranking, judgments, cutoffs):
    relevant = {pid for pid, grade in judgments.items() if grade in {"E", "S"}}
    labels = [judgments.get(pid) for pid in ranking.results]
    ideal = sorted((GAINS[grade] for grade in judgments.values()), reverse=True)
    found = set(ranking.candidates) & relevant
    out = {
        "candidate_coverage": len(found) / len(relevant) if relevant else 0,
        "candidate_hit": float(bool(found)),
        "candidate_count": len(ranking.candidates),
    }
    for k in cutoffs:
        hits = [i for i, grade in enumerate(labels[:k], 1) if grade in {"E", "S"}]
        dcg = sum(GAINS.get(grade, 0) / math.log2(i + 2) for i, grade in enumerate(labels[:k]))
        idcg = sum(gain / math.log2(i + 2) for i, gain in enumerate(ideal[:k]))
        out.update(
            {
                f"recall@{k}": len(hits) / len(relevant) if relevant else 0,
                f"precision@{k}": len(hits) / k,
                f"ndcg@{k}": dcg / idcg if idcg else 0,
                f"mrr@{k}": 1 / hits[0] if hits else 0,
                f"judged@{k}": sum(grade is not None for grade in labels[:k]) / k,
            }
        )
    return out


def paired_interval(baseline, treatment, seed, samples):
    differences = np.asarray(treatment, dtype=float) - np.asarray(baseline, dtype=float)
    generator = np.random.default_rng(seed)
    means = np.empty(samples)
    for i in range(samples):
        means[i] = generator.choice(differences, size=len(differences)).mean()
    return {"delta": float(differences.mean()), "ci95": np.percentile(means, [2.5, 97.5]).tolist()}


def evaluate(engine, config, queries, mode, understanding):
    top_k = max(config.cutoffs)

    def retrieve(q):
        return engine.search(
            q.text,
            mode,
            understanding,
            top_k,
            config.depth,
            config.rerank_depth,
            config.rrf_constant,
        )

    for q in queries[:5]:
        retrieve(q)
    measurements, scores = [], []
    for query in queries:
        start = time.perf_counter()
        ranking = retrieve(query)
        measurements.append(time.perf_counter() - start)
        scores.append(quality(ranking, query.judgments, config.cutoffs))
    p50, p95, p99 = np.percentile(np.asarray(measurements) * 1000, [50, 95, 99])
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return scores, {
        "latency_ms": {"p50": p50, "p95": p95, "p99": p99},
        "throughput_qps": len(queries) / sum(measurements),
        "process_peak_rss_mib": rss / (1024**2 if sys.platform == "darwin" else 1024),
        "warmup_queries": min(len(queries), 5),
    }
