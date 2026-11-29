import allure

from data import DUPLICATE_EMAIL_MESSAGE


class TestRegistration:
    @allure.title("Уникальный пользователь успешно регистрируется")
    def test_signup_with_unique_email_returns_user_and_token(self, api_client, new_user):
        response = api_client.signup(new_user)

        assert response.status_code == 201
        body = response.json()
        assert body["user"]["email"] == new_user["email"]
        assert isinstance(body["user"]["id"], int)
        token = body["access_token"]["access_token"]
        assert isinstance(token, str) and token.strip()

    @allure.title("Повторная регистрация с тем же email возвращает ошибку")
    def test_signup_with_existing_email_returns_error(self, api_client, registered_user):
        response = api_client.signup(registered_user)

        assert response.status_code == 400
        assert response.json() == {"statusCode": 400, "message": DUPLICATE_EMAIL_MESSAGE}
