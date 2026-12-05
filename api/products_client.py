from api.base_client import ApiClient


class ProductsClient(ApiClient):
    def list(self, **params):
        return self._request("GET", "/products", params=params)

    def get(self, product_id: str):
        return self._request("GET", f"/products/{product_id}")

    def search(self, query: str, page: int = 1):
        return self._request("GET", "/products/search", params={"q": query, "page": page})
