from fastapi.testclient import TestClient

from search.api import create_app
from search.data import Product
from search.engine import BM25, Engine


def test_search_readiness_validation_and_overload(monkeypatch):
    monkeypatch.setenv("SEARCH_MODE", "bm25")
    products = {"a": Product("a", "Blue bottle", "Blue bottle", "Blue bottle")}
    app = create_app(lambda config, modes: Engine(products, BM25(products)))
    with TestClient(app) as client:
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.get("/readyz").json() == {"status": "ready", "mode": "bm25"}
        assert client.get("/search", params={"q": "blue"}).json() == {
            "results": [{"product_id": "a", "title": "Blue bottle"}],
        }
        assert client.get("/search", params={"q": "  "}).status_code == 422
        assert client.get("/search", params={"q": "blue", "k": 101}).status_code == 422
        with app.state.slot:
            response = client.get("/search", params={"q": "blue"})
            assert response.status_code == 503
            assert response.headers["Retry-After"] == "1"
