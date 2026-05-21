import httpx
from fastapi import HTTPException

from core import schemas
from core.settings import settings


class ExternalHttpxClient:
    base_url = settings.EXTERNAL_SERVICE_URL

    def get_item(self, item_id: int) -> schemas.ItemDetailedSchema:
        with httpx.Client() as client:
            response = client.get(f"{self.base_url}/items/{item_id}/")
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Item not found in external service")
            response.raise_for_status()
            return schemas.ItemDetailedSchema(**response.json())

    def get_items(self) -> list[schemas.ItemDetailedSchema]:
        with httpx.Client() as client:
            response = client.get(f"{self.base_url}/items/")
            response.raise_for_status()
            return [schemas.ItemDetailedSchema(**item) for item in response.json()]

    def create_item(self, item_data: dict) -> schemas.ItemDetailedSchema:
        with httpx.Client() as client:
            response = client.post(
                f"{self.base_url}/items/",
                json=item_data,
            )
            response.raise_for_status()
            return schemas.ItemDetailedSchema(**response.json())

    def update_item(self, item_id: int, item_data: dict) -> schemas.ItemDetailedSchema:
        with httpx.Client() as client:
            response = client.patch(
                f"{self.base_url}/items/{item_id}/",
                json=item_data,
            )
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Item not found in external service")
            response.raise_for_status()
            return schemas.ItemDetailedSchema(**response.json())

    def delete_item(self, item_id: int) -> None:
        with httpx.Client() as client:
            response = client.delete(f"{self.base_url}/items/{item_id}/")
            if response.status_code == 404:
                raise HTTPException(status_code=404, detail="Item not found in external service")
            response.raise_for_status()


external_httpx_client = ExternalHttpxClient()
