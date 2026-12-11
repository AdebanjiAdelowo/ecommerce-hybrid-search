import faiss
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from search.data import FIELDS, Product, load_catalog, load_queries
from search.engine import BM25, Engine, Ranking, fuse, understand
from search.evaluation import paired_interval, quality
from search.runtime import Dense


def test_catalog_isolated_and_test_overlap_excluded(tmp_path):
    products = tmp_path / "products.parquet"
    examples = tmp_path / "examples.parquet"
    pq.write_table(
        pa.Table.from_pylist(
            [
                {
                    **dict.fromkeys(FIELDS),
                    "product_title": "Blue bottle",
                    "product_id": pid,
                    "product_locale": "us",
                }
                for pid in ("a", "unjudged")
            ]
        ),
        products,
    )
    pq.write_table(
        pa.Table.from_pylist(
            [
                {
                    "product_locale": "us",
                    "product_id": "a",
                    "esci_label": "E",
                    "query_id": qid,
                    "query": text,
                    "split": split,
                    "small_version": small,
                }
                for qid, text, split, small in (
                    (1, "BLUE-BOTTLE", "train", 0),
                    (2, "blue bottle", "test", 1),
                    (3, "blue jar", "test", 1),
                    (1, "new wording", "test", 1),
                )
            ]
        ),
        examples,
    )
    assert list(load_catalog(products, "us")) == ["a", "unjudged"]
    queries, audit = load_queries(examples, "us", "test")
    assert [query.id for query in queries] == ["3"]
    assert audit["excluded_test_overlap"] == 2


class TestEncoder:
    __test__ = False

    def encode(self, texts, **kwargs):
        return np.array([[0, 1] if text == "exact words" else [1, 0] for text in texts])


class TestCross:
    __test__ = False

    def score(self, pairs):
        return [float(text == "other words") for _, text in pairs]


def test_bm25_faiss_fusion_rerank():
    products = {
        pid: Product(pid, text, text, text)
        for pid, text in [("a", "exact words"), ("b", "other words")]
    }
    sparse = BM25(products)
    index = faiss.IndexFlatIP(2)
    dense = Dense(TestEncoder(), index, list(products), 2)
    index.add(dense.encode(["exact words", "other words"]))
    engine = Engine(products, sparse, dense, TestCross())
    assert sparse.rank("exact", 3) == ["a"]
    assert dense.rank("exact words", 3) == ["a", "b"]
    assert fuse(["a", "b"], ["b"]) == ["b", "a"]
    assert fuse(["a", "a", "b"], ["b"]) == ["b", "a"]
    assert engine.search("exact words", "hybrid", "raw", 1, 2, 2).results == ["a"]
    assert engine.search("exact words", "rerank", "raw", 1, 2, 2) == Ranking(["b"], ["a", "b"])
    assert understand(" 12INCHES ", "units") == "12 in"


def test_metrics_handle_unjudged_and_missing_relevant():
    scores = quality(Ranking(["z", "a"], ["z", "a", "b"]), {"a": "S", "b": "E"}, [1, 2])
    assert scores["candidate_coverage"] == 1
    assert scores["recall@2"] == scores["precision@2"] == scores["mrr@2"] == 0.5
    assert scores["ndcg@1"] == 0
    assert scores["judged@2"] == 0.5
    assert 0 < scores["ndcg@2"] < 0.1
    assert paired_interval([0.0, 0.5], [0.5, 1.0], 42, 100) == {
        "delta": 0.5,
        "ci95": [0.5, 0.5],
    }
