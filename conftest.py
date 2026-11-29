from contextlib import contextmanager

import pytest

from api_client import DeskApiClient
from data import (
    build_listing_payload,
    build_updated_listing_payload,
    build_user_payload,
    listing_details,
)
from email_generator import generate_unique_email


@pytest.fixture
def api_client():
    return DeskApiClient()


@pytest.fixture
def new_user():
    return build_user_payload(generate_unique_email())


@pytest.fixture
def registered_user(api_client, new_user):
    response = api_client.signup(new_user)
    assert response.status_code == 201
    return new_user


def _delete_remaining_listings(api_client, user_id, email, token):
    listings = api_client.get_user_listings(user_id, token)
    ids = [row["id"] for row in listings if row["ownerEmail"] == email]
    if not ids:
        return

    statuses = {}
    for listing_id in ids:
        response = api_client.delete_listing(listing_id, token)
        statuses[listing_id] = response.status_code
    assert all(code == 200 for code in statuses.values()), (
        f"Очистка объявлений вернула коды {statuses}"
    )
    remaining = api_client.get_user_listings(user_id, token)
    remaining_ids = [row["id"] for row in remaining if row["id"] in ids]
    assert not remaining_ids, f"После очистки остались объявления {remaining_ids}"


@contextmanager
def _new_listing_owner(api_client, user_data):
    response = api_client.signup(user_data)
    assert response.status_code == 201
    body = response.json()
    assert body["user"]["email"] == user_data["email"]
    user_id = body["user"]["id"]
    token = body["access_token"]["access_token"]
    try:
        yield {"id": user_id, "access_token": token}
    finally:
        _delete_remaining_listings(api_client, user_id, user_data["email"], token)


@pytest.fixture
def authorized_user(api_client, new_user):
    with _new_listing_owner(api_client, new_user) as user:
        yield user


@pytest.fixture
def other_authorized_user(api_client, authorized_user):
    other_data = build_user_payload(generate_unique_email())
    with _new_listing_owner(api_client, other_data) as user:
        assert user["id"] != authorized_user["id"]
        control = api_client.create_listing(build_listing_payload(), user["access_token"])
        assert control.status_code == 201, "Второй пользователь не смог создать своё объявление"
        assert control.json()["owner"] == user["id"]
        yield user


@pytest.fixture
def new_listing():
    return build_listing_payload()


@pytest.fixture
def updated_listing():
    return build_updated_listing_payload()


@pytest.fixture
def created_listing(api_client, authorized_user, new_listing):
    token = authorized_user["access_token"]
    response = api_client.create_listing(new_listing, token)
    assert response.status_code == 201
    listing = api_client.find_listing(response.json()["id"], token)
    assert listing is not None, "Созданное объявление отсутствует в каталоге"
    assert listing["owner"] == authorized_user["id"]
    assert listing_details(listing) == new_listing
    return listing
