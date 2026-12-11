"""Stage clean project source and private runtime metadata for a Kaggle T4 benchmark."""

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
    SEARCH_SOURCE_COMMIT=COMMIT, CUDA_VISIBLE_DEVICES="0", HF_HUB_DISABLE_XET="1",
    TOKENIZERS_PARALLELISM="false", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
)
uv = shutil.which("uv")
if uv is None:
    bootstrap = checkout / ".bootstrap"
    run(sys.executable, "-m", "venv", str(bootstrap))
    run(str(bootstrap / "bin/python"), "-m", "pip", "install", "uv==0.11.16")
    uv = str(bootstrap / "bin/uv")
run(uv, "venv", "--system-site-packages", "--python", sys.executable, ".venv")
python = str(checkout / ".venv/bin/python")
run(uv, "pip", "install", "--no-deps", "--python", python, "-r", str(requirements))
run(python, "-c", (
    "import numpy, faiss, torch, sentence_transformers; "
    "assert torch.cuda.is_available(); "
    "assert 'T4' in torch.cuda.get_device_name(0); "
    "print(torch.__version__, torch.cuda.get_device_name(0), flush=True)"
))
run("sh", "scripts/fetch-esci.sh")
index_start = time.monotonic()
run(python, "-m", "search.cli", "index", "--device", "cuda")
index_seconds = time.monotonic() - index_start

hardware = "Kaggle T4 x2 session, CUDA index on one T4, benchmark inference on host CPU"
run(python, "-m", "search.cli", "benchmark", "--split", "test", "--limit", "300",
    "--hardware", hardware, "--output", str(output / "full-test-kaggle.json"))
(output / "runtime-kaggle.json").write_text(json.dumps({
    "git_commit": COMMIT, "index_seconds": index_seconds,
    "total_seconds": time.monotonic() - started,
    "cpu_model": next((line.split(":", 1)[1].strip()
        for line in Path("/proc/cpuinfo").read_text().splitlines()
        if line.startswith("model name")), None),
}, indent=2))
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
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
    source = (
        KERNEL.replace("__COMMIT__", repr(commit))
        .replace("__ARCHIVE__", repr(base64.b64encode(archive).decode()))
        .replace("__DEPENDENCIES__", repr(deps))
    )
    compile(source, "run.py", "exec")
    (args.destination / "run.py").write_text(source)
    (args.destination / "kernel-metadata.json").write_text(
        json.dumps(
            {
                "id": f"{args.owner}/ecommerce-hybrid-search-esci-benchmark",
                "title": "Ecommerce Hybrid Search ESCI Benchmark",
                "language": "python",
                "code_file": "run.py",
                "kernel_type": "script",
                "is_private": True,
                "enable_gpu": True,
                "machine_shape": "NvidiaTeslaT4",
                "enable_internet": True,
                "dataset_sources": [],
                "competition_sources": [],
                "kernel_sources": [],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
