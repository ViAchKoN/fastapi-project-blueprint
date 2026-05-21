import json

from fastapi import status

from tests import factories


def test_get_item_detailed_requests_external_not_found(
    fastapi_test_client,
    external_service_requests_mock,
):
    item = factories.models_factory.ItemModelFactory.create()

    response = fastapi_test_client.get(f"/items/requests/detailed/{item.id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_patch_item_detailed_requests_external_not_found(
    fastapi_test_client,
    external_service_requests_mock,
):
    item = factories.models_factory.ItemModelFactory.create()
    update_data = factories.schemas_factory.ItemDetailedBaseSchemaFactory.create()

    response = fastapi_test_client.patch(
        f"/items/requests/detailed/{item.id}",
        data=json.dumps({"update_data": update_data.dict()}, default=str),
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_delete_item_detailed_requests_external_not_found(
    fastapi_test_client,
    external_service_requests_mock,
):
    item = factories.models_factory.ItemModelFactory.create()

    response = fastapi_test_client.delete(f"/items/requests/detailed/{item.id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_get_item_detailed_requests(
    fastapi_test_client,
    external_service_requests_mock,
):
    item = factories.models_factory.ItemModelFactory.create()
    expected = factories.schemas_factory.ItemDetailedSchemaFactory.create(id=item.id).dict()
    external_service_requests_mock.add_item(item_id=item.id, item_data=expected)

    response = fastapi_test_client.get(f"/items/requests/detailed/{item.id}")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == expected


def test_get_items_detailed_requests(
    fastapi_test_client,
    external_service_requests_mock,
):
    expected_items = [
        factories.schemas_factory.ItemDetailedSchemaFactory.create().dict()
        for _ in range(3)
    ]
    for item in expected_items:
        external_service_requests_mock.add_item(item_id=item["id"], item_data=item)

    response = fastapi_test_client.get("/items/requests/detailed")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == expected_items


def test_post_items_detailed_requests(
    fastapi_test_client,
    external_service_requests_mock,
):
    item_to_add = factories.schemas_factory.ItemDetailedBaseSchemaFactory.create()

    response = fastapi_test_client.post(
        "/items/requests/detailed",
        data=json.dumps({"items": [item_to_add.dict()]}, default=str),
    )

    assert response.status_code == status.HTTP_200_OK

    response_data = response.json()
    assert len(response_data) == 1

    created_id = response_data[0]["id"]
    expected = {
        "id": created_id,
        "name": item_to_add.name,
        "number": item_to_add.number,
        "is_valid": item_to_add.is_valid,
        "description": item_to_add.description,
        "tags": item_to_add.tags,
        "external_id": item_to_add.external_id,
    }
    assert response_data[0] == expected
    assert external_service_requests_mock.items[created_id] == expected


def test_patch_item_detailed_requests(
    fastapi_test_client,
    external_service_requests_mock,
):
    item = factories.models_factory.ItemModelFactory.create()
    external_service_requests_mock.add_item(item_id=item.id, item_data={"id": item.id})

    update_data = factories.schemas_factory.ItemDetailedBaseSchemaFactory.create()

    response = fastapi_test_client.patch(
        f"/items/requests/detailed/{item.id}",
        data=json.dumps({"update_data": update_data.dict()}, default=str),
    )

    assert response.status_code == status.HTTP_200_OK

    expected = {
        "id": item.id,
        "name": update_data.name,
        "number": update_data.number,
        "is_valid": update_data.is_valid,
        "description": update_data.description,
        "tags": update_data.tags,
        "external_id": update_data.external_id,
    }
    assert external_service_requests_mock.items[item.id] == expected
    assert response.json() == expected


def test_delete_item_detailed_requests(
    fastapi_test_client,
    external_service_requests_mock,
):
    item = factories.models_factory.ItemModelFactory.create()
    external_service_requests_mock.add_item(item_id=item.id, item_data={"id": item.id})

    response = fastapi_test_client.delete(f"/items/requests/detailed/{item.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert item.id not in external_service_requests_mock.items
