import allure

from data import DELETED_LISTING_MESSAGE


class TestDeleteListing:
    @allure.title("Владелец удаляет объявление, и оно исчезает из каталога")
    def test_owner_can_delete_listing(self, api_client, authorized_user, created_listing):
        listing_id = created_listing["id"]
        token = authorized_user["access_token"]
        response = api_client.delete_listing(listing_id, token)
        saved = api_client.find_listing(listing_id, token)

        assert response.status_code == 200
        assert response.json() == {"message": DELETED_LISTING_MESSAGE}
        assert saved is None, f"Объявление {listing_id} осталось в каталоге после удаления"
