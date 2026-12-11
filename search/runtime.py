"""Load a shared ranking configuration for CLI, benchmarks and service."""

import hashlib
import json
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import faiss
import numpy as np

from search.data import load_catalog
from search.engine import BM25, Engine


@dataclass(frozen=True)
class Config:
    locale: str
    products: str
    examples: str
    index: str
    device: str
    threads: int
    batch_size: int
    dense_model: str
    dense_revision: str
    cross_model: str
    cross_revision: str
    depth: int
    rerank_depth: int
    rrf_constant: int
    cutoffs: list[int]
    seed: int
    bootstrap_samples: int
    catalog_limit: int = 0

    def __post_init__(self):
        if (
            min(self.cutoffs) < 1
            or max(self.cutoffs) > self.depth
            or not 1 <= self.rerank_depth <= self.depth
            or self.rrf_constant < 1
            or self.catalog_limit < 0
            or min(self.batch_size, self.threads, self.bootstrap_samples) < 1
        ):
            raise ValueError("Invalid retrieval or evaluation limits")


def read_config(path):
    with open(path, "rb") as stream:
        return Config(**tomllib.load(stream))


def checksum(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class Dense:
    def __init__(self, encoder, index, ids, batch_size):
        self.encoder = encoder
        self.index = index
        self.ids = ids
        self.batch_size = batch_size

    def encode(self, texts):
        vectors = self.encoder.encode(
            texts, batch_size=self.batch_size, normalize_embeddings=True, show_progress_bar=False
        )
        return np.ascontiguousarray(vectors, dtype=np.float32)

    def rank(self, query, k):
        _, positions = self.index.search(self.encode([query]), min(k, len(self.ids)))
        return [self.ids[i] for i in positions[0] if i >= 0]


class Cross:
    def __init__(self, model, batch_size):
        self.model = model
        self.batch_size = batch_size

    def score(self, pairs):
        return self.model.predict(pairs, batch_size=self.batch_size, show_progress_bar=False)


def index_manifest_path(path):
    path = Path(path)
    return path.with_suffix(path.suffix + ".json")


def get_dense(config, products, build=False):
    import torch
    from sentence_transformers import SentenceTransformer

    if sys.platform == "darwin" and config.threads != 1:
        raise ValueError("Use threads = 1 for the locked macOS FAISS and PyTorch stack")
    torch.set_num_threads(config.threads)
    faiss.omp_set_num_threads(config.threads)
    path = Path(config.index)
    metadata_path = index_manifest_path(path)
    metadata = {
        "catalog_sha256": checksum(config.products),
        "locale": config.locale,
        "catalog_limit": config.catalog_limit,
        "model": config.dense_model,
        "revision": config.dense_revision,
        "text_schema": 1,
    }
    if not build:
        stored = json.loads(metadata_path.read_text())
        expected = {**metadata, "index_sha256": checksum(path)}
        if any(stored.get(key) != value for key, value in expected.items()):
            raise ValueError("FAISS artifact does not match the catalog and model")
    encoder = SentenceTransformer(
        config.dense_model,
        revision=config.dense_revision,
        device=config.device,
        model_kwargs={"use_safetensors": True},
    )
    ids = list(products)
    dimension = encoder.get_embedding_dimension()
    index = faiss.IndexFlatIP(dimension) if build else faiss.read_index(str(path))
    dense = Dense(encoder, index, ids, config.batch_size)
    if build:
        for i in range(0, len(ids), config.batch_size):
            index.add(
                dense.encode(
                    [products[pid].retrieval_text for pid in ids[i : i + config.batch_size]]
                )
            )
            if i % (config.batch_size * 100) == 0:
                print(f"Indexed {index.ntotal}/{len(ids)}", flush=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        pending = path.with_suffix(path.suffix + ".partial")
        faiss.write_index(index, str(pending))
        metadata["index_sha256"] = checksum(pending)
        metadata["build_device"] = config.device
        pending.replace(path)
        metadata_path.write_text(json.dumps(metadata, indent=2) + "\n")
    if index.ntotal != len(ids) or index.d != dimension:
        raise ValueError("FAISS artifact dimensions do not match the catalog and model")
    return dense


def load_engine(config, modes):
    products = load_catalog(Path(config.products), config.locale, config.catalog_limit)
    sparse = BM25(products) if set(modes) != {"dense"} else None
    dense = get_dense(config, products) if set(modes) - {"bm25"} else None
    reranker = None
    if "rerank" in modes:
        from sentence_transformers import CrossEncoder

        model = CrossEncoder(
            config.cross_model,
            revision=config.cross_revision,
            device=config.device,
            max_length=256,
            model_kwargs={"use_safetensors": True},
        )
        reranker = Cross(model, config.batch_size)
    return Engine(products, sparse, dense, reranker)
