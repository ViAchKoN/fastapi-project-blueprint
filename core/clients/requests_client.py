import requests
from fastapi import HTTPException

from core import schemas
from core.settings import settings


class ExternalRequestsClient:
    base_url = settings.EXTERNAL_SERVICE_URL

    def get_item(self, item_id: int) -> schemas.ItemDetailedSchema:
        response = requests.get(f"{self.base_url}/items/{item_id}/")
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Item not found in external service")
        response.raise_for_status()
        return schemas.ItemDetailedSchema(**response.json())

    def get_items(self) -> list[schemas.ItemDetailedSchema]:
        response = requests.get(f"{self.base_url}/items/")
        response.raise_for_status()
        return [schemas.ItemDetailedSchema(**item) for item in response.json()]

    def create_item(self, item_data: dict) -> schemas.ItemDetailedSchema:
        response = requests.post(
            f"{self.base_url}/items/",
            json=item_data,
        )
        response.raise_for_status()
        return schemas.ItemDetailedSchema(**response.json())

    def update_item(self, item_id: int, item_data: dict) -> schemas.ItemDetailedSchema:
        response = requests.patch(
            f"{self.base_url}/items/{item_id}/",
            json=item_data,
        )
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Item not found in external service")
        response.raise_for_status()
        return schemas.ItemDetailedSchema(**response.json())

    def delete_item(self, item_id: int) -> None:
        response = requests.delete(f"{self.base_url}/items/{item_id}/")
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="Item not found in external service")
        response.raise_for_status()


external_requests_client = ExternalRequestsClient()
