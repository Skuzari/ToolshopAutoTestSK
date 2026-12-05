import uuid

import pytest

from api.users_client import UsersClient
from utils import data_factory


@pytest.mark.sanity
def test_registered_user_can_log_in(users_api, user):
    response = users_api.login(user.email, user.password)

    assert response.status_code == 200


@pytest.mark.sanity
def test_token_identifies_the_logged_in_user(user_api, user):
    response = user_api.me()

    assert response.json().get("email") == user.email


@pytest.mark.progression
def test_wrong_password_is_rejected(users_api, user):
    response = users_api.login(user.email, data_factory.strong_password())

    assert response.status_code == 401


@pytest.mark.progression
def test_unknown_email_is_rejected(users_api):
    response = users_api.login(data_factory.unique_email(), data_factory.strong_password())

    assert response.status_code == 401


@pytest.mark.progression
def test_account_locks_after_three_failed_logins(users_api, user):
    for _ in range(3):
        users_api.login(user.email, data_factory.strong_password())

    response = users_api.login(user.email, user.password)

    assert response.status_code == 423


@pytest.mark.progression
def test_profile_requires_a_token(users_api):
    response = users_api.me()

    assert response.status_code == 401


@pytest.mark.progression
def test_forged_token_is_rejected(http):
    forged = UsersClient(http, token=uuid.uuid4().hex)

    response = forged.me()

    assert response.status_code == 401
