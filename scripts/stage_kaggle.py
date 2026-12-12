"""Stage clean project source for a Kaggle T4 index build or a Kaggle CPU benchmark."""

import argparse
import base64
import json
import subprocess
from pathlib import Path

KERNEL = """
import base64
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

STAGE = __STAGE__
COMMIT = __COMMIT__
ARCHIVE = __ARCHIVE__
DEPENDENCIES = __DEPENDENCIES__

checkout = Path("/tmp/esci-search")
checkout.mkdir()
output = Path("/kaggle/working")
os.chdir(checkout)
with tarfile.open(fileobj=io.BytesIO(base64.b64decode(ARCHIVE)), mode="r:gz") as source:
    source.extractall(filter="data")
requirements = checkout / "requirements-kaggle.txt"
requirements.write_text(DEPENDENCIES)

def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

started = time.monotonic()
print(f"Project source {COMMIT}", flush=True)
if sys.version_info[:2] not in {(3, 12), (3, 13)}:
    raise RuntimeError(f"The locked dependencies require Python 3.12 or 3.13, got {sys.version}")
if shutil.disk_usage(checkout).free < 5 * 1024**3:
    raise RuntimeError("At least 5 GiB is needed for upstream inputs, dependencies and the index")
os.environ.update(
    SEARCH_SOURCE_COMMIT=COMMIT, HF_HUB_DISABLE_XET="1",
    TOKENIZERS_PARALLELISM="false", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
    CUDA_VISIBLE_DEVICES="0" if STAGE == "index" else "",
)
runs = checkout / "runs"
if STAGE == "index":
    # Kaggle keeps /kaggle/working, so the benchmark stage can mount the finished index.
    runs.symlink_to(output)
else:
    found = list(Path("/kaggle/input").rglob("catalog.faiss"))
    if len(found) != 1:
        raise RuntimeError(f"Expected one catalog.faiss from the index stage, found {found}")
    runs.mkdir()
    for name in ("catalog.faiss", "catalog.faiss.json"):
        (runs / name).symlink_to(found[0].with_name(name))
uv = shutil.which("uv")
if uv is None:
    bootstrap = checkout / ".bootstrap"
    run(sys.executable, "-m", "venv", str(bootstrap))
    run(str(bootstrap / "bin/python"), "-m", "pip", "install", "uv==0.11.16")
    uv = str(bootstrap / "bin/uv")
run(uv, "venv", "--system-site-packages", "--python", sys.executable, ".venv")
python = str(checkout / ".venv/bin/python")
run(uv, "pip", "install", "--no-deps", "--python", python, "-r", str(requirements))
if STAGE == "index":
    run(python, "-c", (
        "import numpy, faiss, torch, sentence_transformers; "
        "assert torch.cuda.is_available(); "
        "assert 'T4' in torch.cuda.get_device_name(0); "
        "print(torch.__version__, torch.cuda.get_device_name(0), flush=True)"
    ))
run("sh", "scripts/fetch-esci.sh")
stage_start = time.monotonic()
if STAGE == "index":
    run(python, "-m", "search.cli", "index", "--device", "cuda")
else:
    run(python, "-m", "search.cli", "benchmark", "--split", "test", "--limit", "300",
        "--hardware", "Kaggle CPU session, index built on a Kaggle T4",
        "--output", str(output / "full-test-kaggle.json"))
(output / f"runtime-{STAGE}.json").write_text(json.dumps({
    "git_commit": COMMIT, "stage_seconds": time.monotonic() - stage_start,
    "total_seconds": time.monotonic() - started,
    "cpu_model": next((line.split(":", 1)[1].strip()
        for line in Path("/proc/cpuinfo").read_text().splitlines()
        if line.startswith("model name")), None),
}, indent=2))
"""

INDEX_SLUG = "ecommerce-hybrid-search-esci-index"
BENCHMARK_SLUG = "ecommerce-hybrid-search-esci-benchmark"


def kernel_metadata(owner, stage):
    gpu = stage == "index"
    metadata = {
        "id": f"{owner}/{INDEX_SLUG if gpu else BENCHMARK_SLUG}",
        "title": f"Ecommerce Hybrid Search ESCI {stage.title()}",
        "language": "python",
        "code_file": "run.py",
        "kernel_type": "script",
        "is_private": True,
        "enable_gpu": gpu,
        "enable_internet": True,
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [] if gpu else [f"{owner}/{INDEX_SLUG}"],
    }
    if gpu:
        metadata["machine_shape"] = "NvidiaTeslaT4"
    return metadata


def render_kernel(stage, commit, archive, dependencies):
    source = (
        KERNEL.replace("__STAGE__", repr(stage))
        .replace("__COMMIT__", repr(commit))
        .replace("__ARCHIVE__", repr(base64.b64encode(archive).decode()))
        .replace("__DEPENDENCIES__", repr(dependencies))
    )
    compile(source, "run.py", "exec")
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("index", "benchmark"))
    parser.add_argument("owner")
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=False)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if subprocess.check_output(["git", "status", "--porcelain"], text=True).strip():
        raise ValueError("Commit or stash all tracked changes before staging a run")
    archive = subprocess.check_output(
        [
            "git",
            "archive",
            "--format=tar.gz",
            commit,
            "search",
            "configs",
            "scripts/fetch-esci.sh",
            "uv.lock",
            "pyproject.toml",
        ]
    )
    deps = subprocess.check_output(
        [
            "uv",
            "export",
            "--offline",
            "--locked",
            "--extra",
            "neural",
            "--no-dev",
            "--no-hashes",
            "--no-emit-package",
            "torch",
            "--no-emit-project",
        ],
        text=True,
    )
    (args.destination / "run.py").write_text(render_kernel(args.stage, commit, archive, deps))
    (args.destination / "kernel-metadata.json").write_text(
        json.dumps(kernel_metadata(args.owner, args.stage), indent=2)
    )


if __name__ == "__main__":
    main()
