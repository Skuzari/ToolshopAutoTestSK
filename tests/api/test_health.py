import pytest

pytestmark = pytest.mark.sanity


def test_api_reports_healthy_status(system_api):
    response = system_api.status()

    assert response.status_code == 200
