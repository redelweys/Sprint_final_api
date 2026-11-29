import allure

from data import DEFAULT_USER_NAME


class TestLogin:
    @allure.title("Ранее зарегистрированный пользователь успешно авторизуется")
    def test_signin_registered_user_returns_user_data(self, api_client, registered_user):
        response = api_client.signin(registered_user)

        assert response.status_code == 201
        body = response.json()
        assert body["user"]["email"] == registered_user["email"]
        assert isinstance(body["user"]["id"], int)
        assert body["user"]["name"] == DEFAULT_USER_NAME
        token = body["token"]["access_token"]
        assert isinstance(token, str) and token.strip()
