from api.base_client import ApiClient


class UsersClient(ApiClient):
    def register(self, payload: dict):
        return self._request("POST", "/users/register", json=payload)

    def login(self, email: str, password: str):
        return self._request("POST", "/users/login", json={"email": email, "password": password})

    def me(self):
        return self._request("GET", "/users/me")

    def list(self):
        return self._request("GET", "/users")

    def get(self, user_id: str):
        return self._request("GET", f"/users/{user_id}")

    def patch(self, user_id: str, changes: dict):
        return self._request("PATCH", f"/users/{user_id}", json=changes)
