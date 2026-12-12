"""Build indexes and write reproducible evaluation results."""

import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
from dataclasses import asdict, replace
from importlib.metadata import version
from pathlib import Path
from statistics import mean

from search.data import Query, load_catalog, load_queries
from search.evaluation import evaluate, paired_interval
from search.runtime import checksum, get_dense, index_manifest_path, load_engine, read_config

MODES = ("bm25", "dense", "hybrid", "rerank")
UNDERSTANDING = ("raw", "normalize", "units")


def checkpoint_path(output):
    return output.with_suffix(output.suffix + ".partial")


def load_checkpoint(path, header):
    if not path.exists():
        return {}
    saved = json.loads(path.read_text())
    if saved["header"] != header:
        raise ValueError(f"{path} belongs to a different run. Move it or choose another --output")
    return saved["results"]


def save_checkpoint(path, header, results):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps({"header": header, "results": results}, allow_nan=False))
    pending.replace(path)


def run_benchmark(args, config):
    queries, audit = load_queries(Path(config.examples), config.locale, args.split, args.limit)
    if not queries:
        raise ValueError(f"No queries for {args.split}")
    if not args.modes or len(set(args.modes)) != len(args.modes):
        raise ValueError("Provide unique modes")
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], check=False, capture_output=True, text=True
    )
    status = subprocess.run(
        ["git", "status", "--porcelain"], check=False, capture_output=True, text=True
    )
    use_dense = bool(set(args.modes) - {"bm25"})
    report = {
        "config": asdict(config),
        "platform": platform.platform(),
        "hardware": args.hardware,
        "python": platform.python_version(),
        "split": args.split,
        "git_commit": commit.stdout.strip() or os.getenv("SEARCH_SOURCE_COMMIT"),
        "git_dirty": bool(status.stdout.strip()) if status.returncode == 0 else None,
        "source_sha256": {
            path.name: checksum(path) for path in sorted(Path(__file__).parent.glob("*.py"))
        },
        "products_sha256": checksum(config.products),
        "examples_sha256": checksum(config.examples),
        "index_sha256": checksum(config.index) if use_dense else None,
        "index_manifest": (
            json.loads(index_manifest_path(config.index).read_text()) if use_dense else None
        ),
        "lock_sha256": checksum("uv.lock"),
        "query_count": len(queries),
        "ordered_query_ids_sha256": hashlib.sha256(
            "\n".join(query.id for query in queries).encode()
        ).hexdigest(),
        "versions": {
            name: version(name)
            for name in (
                ["faiss-cpu", "numpy", "pyarrow"]
                + (["sentence-transformers", "torch"] if use_dense else [])
            )
        },
        "audit": audit,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = checkpoint_path(output)
    # Round-trip through JSON so the comparison matches what a saved checkpoint holds.
    header = json.loads(json.dumps(report))
    completed = load_checkpoint(checkpoint, header)
    report["systems"] = {}
    previous, comparisons = {}, {}
    query_payload = json.dumps([asdict(query) for query in queries])
    for mode in args.modes:
        for understanding in UNDERSTANDING:
            key = f"{mode}/{understanding}"
            if key in completed:
                print(f"Resumed {key}", flush=True)
            else:
                # Isolate each variant so peak RSS includes only its own loaded components.
                process = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "search.cli",
                        "--config",
                        args.config,
                        "measure",
                        "--mode",
                        mode,
                        "--understanding",
                        understanding,
                    ],
                    check=True,
                    input=query_payload,
                    stdout=subprocess.PIPE,
                    text=True,
                )
                completed[key] = json.loads(process.stdout)
                save_checkpoint(checkpoint, header, completed)
            result = completed[key]
            scores = result["scores"]
            report["catalog_size"] = result["catalog_size"]
            report["catalog_relevant_coverage"] = result["catalog_relevant_coverage"]
            report["systems"][key] = {
                "quality": {metric: mean(row[metric] for row in scores) for metric in scores[0]},
                "performance": result["performance"],
            }
            previous[key] = scores
            # Keep aggregates in the log in case a hosted run discards its output files.
            print(f"Measured {key} {json.dumps(report['systems'][key])}", flush=True)

    for key, scores in previous.items():
        mode, understanding = key.split("/")
        refs = set()
        if mode != "bm25" and "bm25/raw" in previous:
            refs.add("bm25/raw")
        if understanding != "raw":
            refs.add(f"{mode}/raw")
        if mode == "hybrid" and f"dense/{understanding}" in previous:
            refs.add(f"dense/{understanding}")
        if mode == "rerank" and f"hybrid/{understanding}" in previous:
            refs.add(f"hybrid/{understanding}")
        for ref in sorted(refs):
            comparisons[f"{key} minus {ref}"] = {
                metric: paired_interval(
                    [row[metric] for row in previous[ref]],
                    [row[metric] for row in scores],
                    config.seed,
                    config.bootstrap_samples,
                )
                for metric in scores[0]
            }
    report["paired_bootstrap"] = comparisons
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    checkpoint.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/local.toml")
    commands = parser.add_subparsers(dest="command", required=True)
    index = commands.add_parser("index")
    index.add_argument("--device", choices=("cpu", "mps", "cuda"), help="Index build device")
    bench = commands.add_parser("benchmark")
    bench.add_argument("--modes", nargs="+", choices=MODES, default=MODES)
    bench.add_argument("--output", default="runs/benchmark.json")
    bench.add_argument("--hardware", required=True)
    measure = commands.add_parser("measure")
    measure.add_argument("--mode", choices=MODES, required=True)
    measure.add_argument("--understanding", choices=UNDERSTANDING, required=True)
    bench.add_argument("--split", choices=("dev", "test"), default="dev")
    bench.add_argument("--limit", type=int, default=0, help="0 uses the complete split")
    args = parser.parse_args()
    if getattr(args, "limit", 0) < 0:
        parser.error("--limit must be nonnegative")
    config = read_config(args.config)
    if args.command == "index":
        if args.device:
            config = replace(config, device=args.device)
        get_dense(
            config,
            load_catalog(Path(config.products), config.locale, config.catalog_limit),
            build=True,
        )
    elif args.command == "benchmark":
        run_benchmark(args, config)
    else:
        queries = [Query(**row) for row in json.load(sys.stdin)]
        engine = load_engine(config, (args.mode,))
        scores, performance = evaluate(engine, config, queries, args.mode, args.understanding)
        relevant = [
            pid for q in queries for pid, grade in q.judgments.items() if grade in {"E", "S"}
        ]
        print(
            json.dumps(
                {
                    "scores": scores,
                    "performance": performance,
                    "catalog_size": len(engine.products),
                    "catalog_relevant_coverage": (
                        sum(pid in engine.products for pid in relevant) / len(relevant)
                        if relevant
                        else 0
                    ),
                }
            )
        )


if __name__ == "__main__":
    main()
