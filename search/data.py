"""Load catalog metadata independently of the query judgments."""

import hashlib
import re
import unicodedata
from dataclasses import dataclass
from heapq import nsmallest
from pathlib import Path

import pyarrow.compute as pc
import pyarrow.parquet as pq

FIELDS = (
    "product_title",
    "product_brand",
    "product_color",
    "product_bullet_point",
    "product_description",
)
GAINS = {"E": 1.0, "S": 0.1, "C": 0.01, "I": 0.0}


def normalize(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def query_group(text: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", normalize(text)))


def stable_key(text: str) -> bytes:
    return hashlib.sha256(text.encode()).digest()


@dataclass(frozen=True)
class Product:
    id: str
    title: str
    text: str
    retrieval_text: str


@dataclass
class Query:
    id: str
    text: str
    judgments: dict[str, str]


def parquet_rows(path: Path, columns: tuple, filters: list):
    with pq.ParquetFile(path) as source:
        for batch in source.iter_batches(columns=columns, batch_size=4096):
            for column, value in filters:
                batch = batch.filter(pc.equal(batch.column(column), value))
            yield from batch.to_pylist()


def load_catalog(path: Path, locale: str, limit: int = 0) -> dict[str, Product]:
    # Select from product IDs alone before reading wide text for the pilot.
    selected = None
    if limit:
        keys = parquet_rows(path, ("product_locale", "product_id"), [("product_locale", locale)])
        selected = set(
            nsmallest(
                limit, (row["product_id"] for row in keys), key=lambda pid: (stable_key(pid), pid)
            )
        )
    products = {}
    for row in parquet_rows(
        path, ("product_locale", "product_id", *FIELDS), [("product_locale", locale)]
    ):
        product_id = row["product_id"]
        if selected is not None and product_id not in selected:
            continue
        title = row["product_title"] or ""
        parts = [
            (row[field] or "")[:limit]
            for field, limit in zip(FIELDS, (512, 128, 128, 512, 512), strict=True)
        ]
        text = " ".join(parts).strip()
        retrieval_text = " ".join(parts[:3]).strip()
        if product_id in products:
            raise ValueError(f"Duplicate catalog ID: {product_id}")
        products[product_id] = Product(product_id, title, text, retrieval_text)
    if not products:
        raise ValueError(f"Empty catalog for {locale!r}")
    return dict(sorted(products.items()))


def load_queries(path: Path, locale: str, split: str, limit: int = 0):
    columns = (
        "product_locale",
        "query_id",
        "query",
        "split",
        "small_version",
        "product_id",
        "esci_label",
    )
    train_ids, train_texts = set(), set()
    by_split = {"train": {}, "test": {}}
    for row in parquet_rows(path, columns, [("product_locale", locale)]):
        official = row["split"]
        qid = str(row["query_id"])
        query = row["query"]
        if official == "train":
            train_ids.add(qid)
            train_texts.add(query)
        if not row["small_version"]:
            continue
        item = by_split[official].setdefault(qid, Query(qid, query, {}))
        product, label = row["product_id"], row["esci_label"]
        if query != item.text or label not in GAINS:
            raise ValueError(f"Invalid judgment for {qid}")
        if item.judgments.setdefault(product, label) != label:
            raise ValueError(f"Conflicting judgments for {qid}/{product}")

    train_groups = {query_group(text) for text in train_texts}
    official_test = by_split["test"]
    clean_test = [
        q
        for q in official_test.values()
        if q.id not in train_ids and query_group(q.text) not in train_groups
    ]
    dev = [q for q in by_split["train"].values() if stable_key(query_group(q.text))[0] < 51]
    selected = sorted(dev if split == "dev" else clean_test, key=lambda q: (stable_key(q.id), q.id))
    audit = {
        "official_test_queries": len(official_test),
        "excluded_test_overlap": len(official_test) - len(clean_test),
        "dev_queries": len(dev),
    }
    return (selected[:limit] if limit else selected), audit
