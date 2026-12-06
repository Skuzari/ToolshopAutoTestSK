import httpx

from utils.masking import Secret


class ApiClient:
    """Thin wrapper: adds the auth header and returns the raw response to the caller."""

    def __init__(self, http: httpx.Client, token: str | None = None):
        self._http = http
        self._token = token

    def _request(self, method: str, path: str, **kwargs) -> httpx.Response:
        headers = {"Accept": "application/json"}
        if self._token:
            headers["Authorization"] = Secret(f"Bearer {self._token}")
        return self._http.request(method, path, headers=headers, **kwargs)
