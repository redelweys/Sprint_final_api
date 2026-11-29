from secrets import token_hex
from uuid import uuid4


DEFAULT_USER_NAME = "User"
DUPLICATE_EMAIL_MESSAGE = "Почта уже используется"
DELETED_LISTING_MESSAGE = "Объявление удалено успешно"
LISTING_FIELDS = ("name", "category", "condition", "city", "description", "price")


def build_user_payload(email):
    password = f"Qa!{token_hex(12)}"
    return {"email": email, "password": password, "submitPassword": password}


def build_listing_payload():
    return {
        "name": f"API test listing {uuid4().hex}",
        "category": "Хобби",
        "condition": "Новый",
        "city": "Новосибирск",
        "description": "Объявление, созданное API-автотестом",
        "price": 1000,
    }


def build_updated_listing_payload():
    return {
        "name": f"Updated API listing {uuid4().hex}",
        "category": "Авто",
        "condition": "Новый",
        "city": "Санкт-Петербург",
        "description": "Объявление, отредактированное API-автотестом",
        "price": 10000,
        "img1": "null",
        "img2": "null",
        "img3": "null",
    }


def listing_details(listing):
    return {field: listing[field] for field in LISTING_FIELDS}
