"""Render aggregate quality, local performance and paired intervals from benchmark JSON."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    report = json.loads(args.manifest.read_text())
    print(
        f"{report['query_count']:,} {report['split']} query IDs, "
        f"{report['catalog_size']:,} catalog IDs, "
        f"{report['catalog_relevant_coverage']:.2%} judged E/S pair catalog coverage."
    )
    for k in report["config"]["cutoffs"]:
        print(f"\n### Quality at K = {k}\n")
        print("| Variant | Recall | Precision | NDCG | MRR | Judged rate | Candidate coverage |")
        print("|---|---:|---:|---:|---:|---:|---:|")
        for name, result in report["systems"].items():
            stats = result["quality"]
            metrics = [
                stats[f"{metric}@{k}"]
                for metric in ("recall", "precision", "ndcg", "mrr", "judged")
            ]
            metrics.append(stats["candidate_coverage"])
            print(f"| {name} | " + " | ".join(f"{value:.4f}" for value in metrics) + " |")
    print("\n### Local single-stream performance\n")
    print("| Variant | p50 ms | p95 ms | p99 ms | QPS | Peak RSS MiB | Candidate count |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for name, result in report["systems"].items():
        perf = result["performance"]
        values = [perf["latency_ms"][quantile] for quantile in ("p50", "p95", "p99")]
        values.extend(
            (
                perf["throughput_qps"],
                perf["process_peak_rss_mib"],
                result["quality"]["candidate_count"],
            )
        )
        print(f"| {name} | " + " | ".join(f"{value:.2f}" for value in values) + " |")
    print("\n### Paired differences in NDCG@10\n")
    print("| Comparison | Mean delta | 95% confidence interval |")
    print("|---|---:|---:|")
    for comparison, metrics in report["paired_bootstrap"].items():
        if "ndcg@10" in metrics:
            interval = metrics["ndcg@10"]
            lo, hi = interval["ci95"]
            print(f"| {comparison} | {interval['delta']:+.5f} | [{lo:+.5f}, {hi:+.5f}] |")


if __name__ == "__main__":
    main()
