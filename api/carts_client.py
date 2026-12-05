from api.base_client import ApiClient


class CartsClient(ApiClient):
    def create(self):
        return self._request("POST", "/carts", json={})

    def get(self, cart_id: str):
        return self._request("GET", f"/carts/{cart_id}")

    def add_item(self, cart_id: str, product_id: str, quantity: int):
        body = {"product_id": product_id, "quantity": quantity}
        return self._request("POST", f"/carts/{cart_id}", json=body)

    def update_quantity(self, cart_id: str, product_id: str, quantity: int):
        body = {"product_id": product_id, "quantity": quantity}
        return self._request("PUT", f"/carts/{cart_id}/product/quantity", json=body)

    def remove_item(self, cart_id: str, product_id: str):
        return self._request("DELETE", f"/carts/{cart_id}/product/{product_id}")

    def delete(self, cart_id: str):
        return self._request("DELETE", f"/carts/{cart_id}")
