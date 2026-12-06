import httpx

from utils.masking import mask


class SetupError(RuntimeError):
    """Test state could not be prepared, so the test itself never ran."""


def expect_status(response: httpx.Response, status: int) -> httpx.Response:
    if response.status_code != status:
        request = response.request
        raise SetupError(
            f"{request.method} {request.url} returned {response.status_code}, "
            f"expected {status}: {mask(response.text)[:300]}"
        )
    return response
