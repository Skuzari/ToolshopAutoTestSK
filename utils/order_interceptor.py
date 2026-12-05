"""Stops the order request inside the browser, so checkout runs end to end without buying anything."""
import re
from urllib.parse import urlparse

from playwright.sync_api import BrowserContext, Route

# Matched on the path, whatever the host, so a differently configured API URL cannot slip through.
ORDER_URL = re.compile(r"/invoices(/guest)?/?(\?.*)?$")
STUB_INVOICE_NUMBER = "INV-INTERCEPTED"
CASH = "cash-on-delivery"


class OrderInterceptor:
    """Answers the order POST itself and records what the application tried to order."""

    def __init__(self, context: BrowserContext, carts_api):
        self._carts_api = carts_api
        self.orders: list[dict] = []
        context.route(ORDER_URL, self._handle)

    def _handle(self, route: Route):
        request = route.request
        if request.method != "POST":
            route.fallback()
            return
        payload = request.post_data_json
        # Read the cart now: the application deletes it once the order is confirmed.
        cart = self._carts_api.get(payload["cart_id"]).json()
        self.orders.append({"endpoint": urlparse(request.url).path, "payload": payload, "cart": cart})
        route.fulfill(
            status=201,
            headers={
                "Access-Control-Allow-Origin": request.headers.get("origin", "*"),
                "Access-Control-Allow-Credentials": "true",
            },
            json={"id": "intercepted", "invoice_number": STUB_INVOICE_NUMBER},
        )

    def summary(self) -> list[dict]:
        """The parts of each attempted order that the tests care about."""
        return [
            {
                "endpoint": order["endpoint"],
                "items": [(item["product"]["name"], item["quantity"]) for item in order["cart"]["cart_items"]],
                "payment_method": order["payload"]["payment_method"],
                "postal_code": order["payload"]["billing_postal_code"],
                "guest_email": order["payload"].get("guest_email"),
            }
            for order in self.orders
        ]
