"""Catalog-wide retrieval and bounded reranking."""

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from heapq import nsmallest

from search.data import Product, normalize


def tokens(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", normalize(text))


def understand(query: str, method: str) -> str:
    if method == "raw":
        return query
    text = normalize(query)
    if method == "units":
        text = re.sub(
            r"\b(\d+(?:\.\d+)?)\s*(inches|inch|in|lbs|pounds|lb|oz|ounces)\b",
            lambda m: (
                f"{m[1]} "
                + {
                    "inches": "in",
                    "inch": "in",
                    "in": "in",
                    "lbs": "lb",
                    "pounds": "lb",
                    "lb": "lb",
                    "oz": "oz",
                    "ounces": "oz",
                }[m[2]]
            ),
            text,
        )
    return text


class BM25:
    def __init__(self, products: dict[str, Product], k1=1.2, b=0.75):
        postings = defaultdict(list)
        lengths = {}
        for pid, product in products.items():
            terms = Counter(tokens(product.retrieval_text))
            lengths[pid] = terms.total()
            for word, count in terms.items():
                postings[word].append((pid, count))
        average = sum(lengths.values()) / len(lengths) or 1
        for term, matches in postings.items():
            idf = math.log1p((len(products) - len(matches) + 0.5) / (len(matches) + 0.5))
            postings[term] = [
                (pid, idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * lengths[pid] / average)))
                for pid, tf in matches
            ]

        self.postings = dict(postings)

    def rank(self, query, k):
        scores = defaultdict(float)
        for word in dict.fromkeys(tokens(query)):
            for pid, score in self.postings.get(word, ()):
                scores[pid] += score
        return nsmallest(k, scores, key=lambda pid: (-scores[pid], pid))


def fuse(*rankings: list[str], constant: int = 60) -> list[str]:
    scores = defaultdict(float)
    for ranking in rankings:
        for rank, pid in enumerate(dict.fromkeys(ranking), 1):
            scores[pid] += 1 / (constant + rank)
    return sorted(scores, key=lambda pid: (-scores[pid], pid))


@dataclass
class Ranking:
    results: list[str]
    candidates: list[str]


class Engine:
    def __init__(self, products, sparse, dense=None, reranker=None):
        self.products = products
        self.sparse = sparse
        self.dense = dense
        self.reranker = reranker

    def search(self, query, mode, understanding, top_k, depth, rerank_depth, rrf_constant=60):
        query = understand(query, understanding)
        sparse = self.sparse.rank(query, depth) if mode != "dense" else []
        if mode == "bm25":
            return Ranking(sparse[:top_k], sparse)
        dense = self.dense.rank(query, depth)
        if mode == "dense":
            return Ranking(dense[:top_k], dense)
        fused = fuse(sparse, dense, constant=rrf_constant)
        if mode == "hybrid":
            return Ranking(fused[:top_k], fused)
        head = fused[:rerank_depth]
        if head:
            pairs = [(query, self.products[pid].text) for pid in head]
            scores = self.reranker.score(pairs)
            head = [
                pid
                for _, pid in sorted(zip(scores, head, strict=True), key=lambda entry: -entry[0])
            ]
        return Ranking((head + fused[rerank_depth:])[:top_k], fused)
