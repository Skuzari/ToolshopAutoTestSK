from api.base_client import ApiClient


class InvoicesClient(ApiClient):
    def create(self, payload: dict):
        return self._request("POST", "/invoices", json=payload)

    def create_guest(self, payload: dict):
        return self._request("POST", "/invoices/guest", json=payload)

    def get(self, invoice_id: str):
        return self._request("GET", f"/invoices/{invoice_id}")

    def list(self):
        return self._request("GET", "/invoices")

    def check_payment(self, payment_method: str, payment_details: dict):
        body = {"payment_method": payment_method, "payment_details": payment_details}
        return self._request("POST", "/payment/check", json=body)
