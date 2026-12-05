from api.base_client import ApiClient


class SystemClient(ApiClient):
    def status(self):
        return self._request("GET", "/status")

    def lookup_postcode(self, country: str, postcode: str, house_number: str):
        params = {"country": country, "postcode": postcode, "house_number": house_number}
        return self._request("GET", "/postcode-lookup", params=params)
