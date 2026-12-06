"""Shared configuration: run guards, random seed, health check, flaky reporting and API fixtures."""
import os
import random
import secrets
from dataclasses import dataclass
from pathlib import Path

import allure
import httpx
import pytest

from api.carts_client import CartsClient
from api.invoices_client import InvoicesClient
from api.products_client import ProductsClient
from api.system_client import SystemClient
from api.users_client import UsersClient
from config.settings import Settings, load_settings
from utils import data_factory
from utils.catalog import is_eco, is_purchasable
from utils.masking import Secret, mask, mask_directory
from utils.setup import SetupError, expect_status

MAX_WORKERS = 4
MAX_UI_TESTS = 10
UI_DIR = Path(__file__).parent / "ui"
FLAKY: set[str] = set()


def _is_worker(config) -> bool:
    return hasattr(config, "workerinput")


# ---------------------------------------------------------------- random seed

def pytest_addoption(parser):
    parser.addoption("--seed", type=int, default=None, help="Replay the random test data of an earlier run.")


def _resolve_seed(config) -> int:
    """One seed per run: handed to xdist workers, taken from --seed / TOOLSHOP_SEED, or new."""
    if _is_worker(config):
        return config.workerinput["seed"]
    requested = config.getoption("seed")
    if requested is None:
        requested = os.getenv("TOOLSHOP_SEED") or secrets.randbelow(1_000_000)
    return int(requested)


@pytest.hookimpl(optionalhook=True)
def pytest_configure_node(node):
    node.workerinput["seed"] = node.config.seed


def pytest_report_header(config):
    return f"random seed: {config.seed} (replay with --seed={config.seed})"


@pytest.fixture
def rng(request) -> random.Random:
    """Seeded per test, so a rerun or a replay makes the same picks, whatever the worker or order."""
    seed = request.config.seed
    allure.attach(str(seed), "random seed", allure.attachment_type.TEXT)
    return random.Random(f"{seed}:{request.node.nodeid}")


# ---------------------------------------------------------------- run guards

def pytest_configure(config):
    config.seed = _resolve_seed(config)
    workers = config.getoption("numprocesses", default=None)
    if isinstance(workers, int) and workers > MAX_WORKERS:
        raise pytest.UsageError(f"At most {MAX_WORKERS} parallel workers are allowed, got {workers}.")


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(items):
    ui_tests = [item for item in items if UI_DIR in item.path.parents]
    if len(ui_tests) > MAX_UI_TESTS:
        raise pytest.UsageError(f"At most {MAX_UI_TESTS} UI tests are allowed, collected {len(ui_tests)}.")
    unmarked = [i.nodeid for i in items if not (i.get_closest_marker("sanity") or i.get_closest_marker("progression"))]
    if unmarked:
        raise pytest.UsageError(f"Tests without a sanity/progression marker: {unmarked}")


def pytest_sessionstart(session):
    """Fail the whole run early, once, when Toolshop is unavailable."""
    config = session.config
    if _is_worker(config) or config.option.collectonly:
        return
    settings = load_settings()
    for name, url in (("API", f"{settings.api_url}/status"), ("web application", settings.web_url)):
        try:
            httpx.get(url, timeout=settings.api_timeout_seconds, follow_redirects=True).raise_for_status()
        except httpx.HTTPError as error:
            pytest.exit(f"Health check failed: the Toolshop {name} is unavailable at {url} ({error})", returncode=3)


# --------------------------------------------------------- credential masking

def pytest_unconfigure(config):
    """After every worker has finished writing: mask the report files and traces."""
    if _is_worker(config):
        return
    for option in ("allure_report_dir", "output"):
        directory = config.getoption(option, default=None)
        if directory:
            mask_directory(directory)


# ------------------------------------------------------------ flaky reporting

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"report_{report.when}", report)
    _mask_report(report)


def _mask_report(report):
    """What is printed to the (public) CI log. Playwright call logs repeat typed values."""
    if report.failed:
        text = report.longreprtext
        if mask(text) != text:
            report.longrepr = mask(text)
    report.sections = [(name, mask(content)) for name, content in report.sections]


def pytest_runtest_logreport(report):
    if report.outcome == "rerun":
        FLAKY.add(report.nodeid)


def pytest_terminal_summary(terminalreporter, config):
    terminalreporter.line(f"random seed: {config.seed} (replay with --seed={config.seed})")
    if not FLAKY:
        return
    terminalreporter.section("FLAKY: retried tests that must be debugged")
    for nodeid in sorted(FLAKY):
        terminalreporter.line(nodeid)
        if os.getenv("GITHUB_ACTIONS"):
            terminalreporter.line(f"::warning title=Flaky test::{nodeid} was retried")
    summary = os.getenv("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write("### Flaky (retried) tests\n" + "".join(f"- `{n}`\n" for n in sorted(FLAKY)))


@pytest.fixture(autouse=True)
def tag_retried_test(request):
    if getattr(request.node, "execution_count", 1) > 1:
        allure.dynamic.tag("flaky")


# ------------------------------------------------------------------- clients

@pytest.fixture(scope="session")
def settings() -> Settings:
    return load_settings()


@pytest.fixture(scope="session")
def http(settings):
    with httpx.Client(base_url=settings.api_url, timeout=settings.api_timeout_seconds) as client:
        yield client


@pytest.fixture
def system_api(http):
    return SystemClient(http)


@pytest.fixture
def users_api(http):
    return UsersClient(http)


@pytest.fixture
def products_api(http):
    return ProductsClient(http)


@pytest.fixture
def carts_api(http):
    return CartsClient(http)


@pytest.fixture
def invoices_api(http):
    return InvoicesClient(http)


# ----------------------------------------------------------------- test data

@dataclass
class User:
    id: str
    email: str
    password: str
    token: str
    address: dict


@pytest.fixture
def address(system_api, rng) -> dict:
    postcode, house_number = data_factory.postcode_input(rng)
    response = system_api.lookup_postcode(data_factory.COUNTRY, postcode, house_number)
    return expect_status(response, 200).json()


@pytest.fixture
def new_user_payload(address, rng) -> dict:
    return data_factory.user_payload(address, rng)


@pytest.fixture
def user_factory(users_api, system_api, rng):
    def create() -> User:
        postcode, house_number = data_factory.postcode_input(rng)
        lookup = system_api.lookup_postcode(data_factory.COUNTRY, postcode, house_number)
        address = expect_status(lookup, 200).json()
        payload = data_factory.user_payload(address, rng)
        created = expect_status(users_api.register(payload), 201).json()
        login = expect_status(users_api.login(payload["email"], payload["password"]), 200).json()
        token = Secret(login["access_token"])
        return User(created["id"], payload["email"], payload["password"], token, address)

    return create


@pytest.fixture
def user(user_factory) -> User:
    return user_factory()


@pytest.fixture(scope="session")
def all_products(http) -> list[dict]:
    """The full catalogue, read once per worker (read-only data)."""
    api = ProductsClient(http)
    first = expect_status(api.list(page=1), 200).json()
    products = list(first["data"])
    for page in range(2, first["last_page"] + 1):
        products += expect_status(api.list(page=page), 200).json()["data"]
    # Sorted by name, because IDs and listing order may differ between runs of the same seed.
    return sorted(products, key=lambda p: p["name"])


@pytest.fixture(scope="session")
def purchasable_products(all_products) -> list[dict]:
    products = [p for p in all_products if is_purchasable(p)]
    if len(products) < 2:
        raise SetupError("The catalogue has fewer than two purchasable products.")
    return products


@pytest.fixture
def product(purchasable_products, rng) -> dict:
    return rng.choice(purchasable_products)


@pytest.fixture
def two_products(purchasable_products, rng) -> list[dict]:
    return rng.sample(purchasable_products, 2)


@pytest.fixture
def eco_product(purchasable_products, rng) -> dict:
    return rng.choice([p for p in purchasable_products if is_eco(p)])


@pytest.fixture
def regular_products(purchasable_products, rng) -> list[dict]:
    """Two products that never qualify for the eco discount."""
    return rng.sample([p for p in purchasable_products if not is_eco(p)], 2)


@pytest.fixture
def cart_id(carts_api) -> str:
    return expect_status(carts_api.create(), 201).json()["id"]


@pytest.fixture
def fill_cart(carts_api, cart_id):
    def fill(*lines: tuple[dict, int]) -> str:
        for item, quantity in lines:
            expect_status(carts_api.add_item(cart_id, item["id"], quantity), 200)
        return cart_id

    return fill
