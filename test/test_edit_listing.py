import allure

from data import listing_details


class TestEditListing:
    @allure.title("Владелец редактирует существующее объявление с сохранением ID")
    def test_owner_can_update_listing(
        self, api_client, authorized_user, created_listing, updated_listing
    ):
        token = authorized_user["access_token"]
        owner_id = authorized_user["id"]
        listing_id = created_listing["id"]
        expected = listing_details(updated_listing)

        response = api_client.update_listing(listing_id, updated_listing, token)
        saved = api_client.get_user_listings(owner_id, token)

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == listing_id
        assert body["owner"] == owner_id
        assert listing_details(body) == expected
        assert [row["id"] for row in saved] == [listing_id], (
            "В каталоге владельца должно остаться одно объявление с исходным ID"
        )
        assert listing_details(saved[0]) == expected

    @allure.title("Попытка редактирования вторым пользователем сохраняет карточку владельца")
    def test_other_user_cannot_update_listing(
        self,
        api_client,
        authorized_user,
        created_listing,
        updated_listing,
        other_authorized_user,
    ):
        response = api_client.update_listing(
            created_listing["id"], updated_listing, other_authorized_user["access_token"]
        )
        saved = api_client.get_user_listings(
            authorized_user["id"], authorized_user["access_token"]
        )

        assert response.status_code == 401
        assert saved == [created_listing], "После отказа карточка владельца изменилась"
