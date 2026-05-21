import json

from fastapi import status

from core.clients.requests_client import external_requests_client
from tests import factories


def test_get_item_detailed_requests(
    fastapi_test_client,
    mocker,
):
    item = factories.models_factory.ItemModelFactory.create()
    expected = factories.schemas_factory.ItemDetailedSchemaFactory.create(id=item.id)

    mocker.patch.object(external_requests_client, "get_item", return_value=expected)

    response = fastapi_test_client.get(f"/items/requests/detailed/{item.id}")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == expected.dict()


def test_get_items_detailed_requests(
    fastapi_test_client,
    mocker,
):
    expected_items = factories.schemas_factory.ItemDetailedSchemaFactory.create_batch(size=3)

    mocker.patch.object(external_requests_client, "get_items", return_value=expected_items)

    response = fastapi_test_client.get("/items/requests/detailed")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [item.dict() for item in expected_items]


def test_post_items_detailed_requests(
    fastapi_test_client,
    mocker,
):
    item_to_add = factories.schemas_factory.ItemDetailedBaseSchemaFactory.create()
    expected = factories.schemas_factory.ItemDetailedSchemaFactory.create()

    mocker.patch.object(external_requests_client, "create_item", return_value=expected)

    response = fastapi_test_client.post(
        "/items/requests/detailed",
        data=json.dumps({"items": [item_to_add.dict()]}, default=str),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [expected.dict()]


def test_patch_item_detailed_requests(
    fastapi_test_client,
    mocker,
):
    item = factories.models_factory.ItemModelFactory.create()
    update_data = factories.schemas_factory.ItemDetailedBaseSchemaFactory.create()
    expected = factories.schemas_factory.ItemDetailedSchemaFactory.create(id=item.id)

    mocker.patch.object(external_requests_client, "update_item", return_value=expected)

    response = fastapi_test_client.patch(
        f"/items/requests/detailed/{item.id}",
        data=json.dumps({"update_data": update_data.dict()}, default=str),
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == expected.dict()


def test_delete_item_detailed_requests(
    fastapi_test_client,
    mocker,
):
    item = factories.models_factory.ItemModelFactory.create()

    mocker.patch.object(external_requests_client, "delete_item", return_value=None)

    response = fastapi_test_client.delete(f"/items/requests/detailed/{item.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_get_item_detailed_requests_external_not_found(
    fastapi_test_client,
    mocker,
):
    from fastapi import HTTPException

    item = factories.models_factory.ItemModelFactory.create()

    mocker.patch.object(
        external_requests_client,
        "get_item",
        side_effect=HTTPException(status_code=404, detail="Item not found in external service"),
    )

    response = fastapi_test_client.get(f"/items/requests/detailed/{item.id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_patch_item_detailed_requests_external_not_found(
    fastapi_test_client,
    mocker,
):
    from fastapi import HTTPException

    item = factories.models_factory.ItemModelFactory.create()
    update_data = factories.schemas_factory.ItemDetailedBaseSchemaFactory.create()

    mocker.patch.object(
        external_requests_client,
        "update_item",
        side_effect=HTTPException(status_code=404, detail="Item not found in external service"),
    )

    response = fastapi_test_client.patch(
        f"/items/requests/detailed/{item.id}",
        data=json.dumps({"update_data": update_data.dict()}, default=str),
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_delete_item_detailed_requests_external_not_found(
    fastapi_test_client,
    mocker,
):
    from fastapi import HTTPException

    item = factories.models_factory.ItemModelFactory.create()

    mocker.patch.object(
        external_requests_client,
        "delete_item",
        side_effect=HTTPException(status_code=404, detail="Item not found in external service"),
    )

    response = fastapi_test_client.delete(f"/items/requests/detailed/{item.id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND
