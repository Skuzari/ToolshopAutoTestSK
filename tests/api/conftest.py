import pytest

from api.invoices_client import InvoicesClient
from api.users_client import UsersClient
from utils import data_factory
from utils.setup import expect_status


@pytest.fixture
def user_api(http, user):
    return UsersClient(http, user.token)


@pytest.fixture
def user_invoices_api(http, user):
    return InvoicesClient(http, user.token)


@pytest.fixture
def intruder(user_factory, user):
    """A second customer, used to probe access to the first one's data."""
    return user_factory()


@pytest.fixture
def intruder_users_api(http, intruder):
    return UsersClient(http, intruder.token)


@pytest.fixture
def intruder_invoices_api(http, intruder):
    return InvoicesClient(http, intruder.token)


@pytest.fixture
def create_invoice(user, user_invoices_api, fill_cart):
    def create(*lines: tuple[dict, int]) -> dict:
        payload = data_factory.invoice_payload(fill_cart(*lines), user.address)
        return expect_status(user_invoices_api.create(payload), 201).json()

    return create


@pytest.fixture
def invoice(create_invoice, product) -> dict:
    return create_invoice((product, 1))
