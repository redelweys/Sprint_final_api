import allure
import requests

from urls import (
    BASE_URL,
    CREATE_LISTING_PATH,
    LISTING_PATH,
    SIGNIN_PATH,
    SIGNUP_PATH,
    UPDATE_LISTING_PATH,
)


REQUEST_TIMEOUT = 10


class DeskApiClient:
    def signup(self, user_data):
        with allure.step("Зарегистрировать пользователя"):
            return requests.post(
                f"{BASE_URL}{SIGNUP_PATH}", json=user_data, timeout=REQUEST_TIMEOUT
            )

    def signin(self, user_data):
        credentials = {"email": user_data["email"], "password": user_data["password"]}
        with allure.step("Войти под учётной записью пользователя"):
            return requests.post(
                f"{BASE_URL}{SIGNIN_PATH}", json=credentials, timeout=REQUEST_TIMEOUT
            )

    @staticmethod
    def _auth_headers(access_token):
        return {"Authorization": f"Bearer {access_token}"}

    @staticmethod
    def _to_multipart(payload):
        return {field: (None, str(value)) for field, value in payload.items()}

    def create_listing(self, listing_data, access_token):
        with allure.step("Создать объявление"):
            return requests.post(
                f"{BASE_URL}{CREATE_LISTING_PATH}",
                headers=self._auth_headers(access_token),
                files=self._to_multipart(listing_data),
                timeout=REQUEST_TIMEOUT,
            )

    def update_listing(self, listing_id, listing_data, access_token):
        with allure.step("Отредактировать объявление"):
            return requests.patch(
                f"{BASE_URL}{UPDATE_LISTING_PATH}{listing_id}",
                headers=self._auth_headers(access_token),
                files=self._to_multipart(listing_data),
                timeout=REQUEST_TIMEOUT,
            )

    def delete_listing(self, listing_id, access_token):
        with allure.step("Удалить объявление"):
            return requests.delete(
                f"{BASE_URL}{LISTING_PATH}{listing_id}",
                headers=self._auth_headers(access_token),
                timeout=REQUEST_TIMEOUT,
            )

    def _get_listings_page(self, page_number, access_token):
        response = requests.get(
            f"{BASE_URL}{LISTING_PATH}{page_number}",
            headers=self._auth_headers(access_token),
            timeout=REQUEST_TIMEOUT,
        )
        assert response.status_code == 200, (
            f"Страница {page_number} каталога вернула HTTP {response.status_code}"
        )
        return response.json()

    def _iter_listings(self, access_token):
        first_page = self._get_listings_page(1, access_token)
        yield from first_page["offers"]
        for page_number in range(2, first_page["totalPages"] + 1):
            yield from self._get_listings_page(page_number, access_token)["offers"]

    def find_listing(self, listing_id, access_token):
        with allure.step("Найти объявление по ID в каталоге"):
            for row in self._iter_listings(access_token):
                if row["id"] == listing_id:
                    return row
            return None

    def get_user_listings(self, user_id, access_token):
        with allure.step("Получить объявления тестового пользователя из каталога"):
            return [
                row
                for row in self._iter_listings(access_token)
                if row["owner"] == user_id
            ]
