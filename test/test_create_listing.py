import allure

from data import listing_details


class TestCreateListing:
    @allure.title("Авторизованный пользователь успешно создаёт объявление")
    def test_authorized_user_can_create_listing(
        self, api_client, authorized_user, new_listing
    ):
        owner_id = authorized_user["id"]
        token = authorized_user["access_token"]
        response = api_client.create_listing(new_listing, token)
        saved = api_client.get_user_listings(owner_id, token)

        assert response.status_code == 201
        body = response.json()
        assert isinstance(body["id"], int)
        assert body["owner"] == owner_id
        assert listing_details(body) == new_listing
        assert [row["id"] for row in saved] == [body["id"]]
        assert listing_details(saved[0]) == new_listing
