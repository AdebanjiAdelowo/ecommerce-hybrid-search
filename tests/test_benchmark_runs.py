import importlib.util
import json
import subprocess
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from search import cli
from search.data import FIELDS

ROOT = Path(__file__).parents[1]


def load_stager():
    spec = importlib.util.spec_from_file_location("stage", ROOT / "scripts/stage_kaggle.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def benchmark(tmp_path, monkeypatch):
    monkeypatch.chdir(ROOT)
    products, examples = tmp_path / "products.parquet", tmp_path / "examples.parquet"
    product = {**dict.fromkeys(FIELDS), "product_title": "Blue bottle"}
    pq.write_table(
        pa.Table.from_pylist([{**product, "product_id": "a", "product_locale": "us"}]), products
    )
    judgment = {"product_locale": "us", "product_id": "a", "esci_label": "E", "query_id": 1}
    pq.write_table(
        pa.Table.from_pylist(
            [{**judgment, "query": "blue bottle", "split": "test", "small_version": 1}]
        ),
        examples,
    )
    config = tmp_path / "config.toml"
    text = (ROOT / "configs/local.toml").read_text()
    for name, path in (("products", products), ("examples", examples)):
        text = text.replace(f"data/raw/shopping_queries_dataset_{name}.parquet", str(path))
    config.write_text(text)
    output = tmp_path / "report.json"

    def run(hardware="test"):
        arguments = ["search", "--config", str(config), "benchmark", "--modes", "bm25"]
        arguments += ["--split", "test", "--hardware", hardware, "--output", str(output)]
        monkeypatch.setattr("sys.argv", arguments)
        cli.main()

    return run, output


def test_interrupted_benchmark_resumes(benchmark, monkeypatch):
    run, output = benchmark
    real, measured = subprocess.run, []

    def interrupt_second_variant(command, **kwargs):
        if "measure" in command:
            measured.append(command[-1])
            if len(measured) == 2:
                raise KeyboardInterrupt
        return real(command, **kwargs)

    monkeypatch.setattr(subprocess, "run", interrupt_second_variant)
    with pytest.raises(KeyboardInterrupt):
        run()
    assert not output.exists()
    partial = cli.checkpoint_path(output)
    assert list(json.loads(partial.read_text())["results"]) == ["bm25/raw"]
    with pytest.raises(ValueError, match="different run"):
        run(hardware="another machine")

    run()
    assert measured == ["raw", "normalize", "normalize", "units"]
    report = json.loads(output.read_text())
    assert list(report["systems"]) == ["bm25/raw", "bm25/normalize", "bm25/units"]
    assert report["systems"]["bm25/raw"]["quality"]["ndcg@10"] == 1
    assert len(report["paired_bootstrap"]) == 2
    assert not partial.exists()


def test_kaggle_stages_separate_gpu_and_cpu_work():
    stager = load_stager()
    index = stager.kernel_metadata("owner", "index")
    bench = stager.kernel_metadata("owner", "benchmark")
    assert index["enable_gpu"] and not bench["enable_gpu"]
    assert bench["kernel_sources"] == [index["id"]]
    for metadata in (index, bench):
        assert metadata["is_private"]
        assert metadata["id"] == "owner/" + metadata["title"].lower().replace(" ", "-")
    for stage in ("index", "benchmark"):
        source = stager.render_kernel(stage, "abc", b"archive", "numpy==2")
        assert f"STAGE = '{stage}'" in source
        assert "__" not in source.split("checkout =")[0]
