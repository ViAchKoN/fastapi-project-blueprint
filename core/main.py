from fastapi import Body, FastAPI, HTTPException

from core import schemas
from core.clients.httpx_client import external_httpx_client
from core.clients.requests_client import external_requests_client
from core.db import queries


app = FastAPI()


@app.get(
    "/",
    summary="Health Check",
    status_code=200,
)
async def health_check() -> dict:
    return {"status": "ok"}


@app.get(
    "/items",
    summary="Get items",
    status_code=200,
    response_model=list[schemas.ItemSchema],
)
def get_items() -> list[schemas.ItemSchema]:
    items = queries.get_items()
    return items


@app.post(
    "/items",
    summary="Add items",
    status_code=200,
    response_model=list[schemas.ItemSchema],
)
def add_items(
    items: list[schemas.ItemBaseSchema] = Body(
        ...,
        embed=True,
    )
) -> list[schemas.ItemSchema]:
    added_items = queries.add_items(items=items)
    return added_items


@app.patch(
    "/items/{item_id}",
    summary="Update an item",
    status_code=200,
    response_model=schemas.ItemSchema,
)
def update_item(
    item_id: int,
    update_data: schemas.ItemBaseSchema = Body(
        ...,
        embed=True,
    ),
) -> None:
    if queries.get_item(item_id=item_id) is None:
        raise HTTPException(status_code=404, detail="Item not found")

    item = queries.update_item(
        item_id=item_id,
        update_data=update_data,
    )
    return item


@app.delete(
    "/items/{item_id}",
    summary="Delete an item",
    status_code=204,
)
def delete_item(item_id: int) -> None:
    if queries.get_item(item_id=item_id) is None:
        raise HTTPException(status_code=404, detail="Item not found")

    queries.delete_item(item_id=item_id)


@app.get(
    "/items/{client_type}/detailed/{item_id}",
    summary="Get an item with external service data",
    status_code=200,
    response_model=schemas.ItemDetailedSchema,
)
def get_item_detailed(
    client_type: schemas.ClientType,
    item_id: int,
) -> schemas.ItemDetailedSchema:
    if queries.get_item(item_id=item_id) is None:
        raise HTTPException(status_code=404, detail="Item not found")

    if client_type == schemas.ClientType.httpx:
        return external_httpx_client.get_item(item_id=item_id)
    else:
        return external_requests_client.get_item(item_id=item_id)


@app.get(
    "/items/{client_type}/detailed",
    summary="Get items with external service data",
    status_code=200,
    response_model=list[schemas.ItemDetailedSchema],
)
def get_items_detailed(client_type: schemas.ClientType) -> list[schemas.ItemDetailedSchema]:
    if client_type == schemas.ClientType.httpx:
        return external_httpx_client.get_items()
    else:
        return external_requests_client.get_items()


@app.post(
    "/items/{client_type}/detailed",
    summary="Add items with external service call",
    status_code=200,
    response_model=list[schemas.ItemDetailedSchema],
)
def add_items_detailed(
    client_type: schemas.ClientType,
    items: list[schemas.ItemDetailedBaseSchema] = Body(
        ...,
        embed=True,
    ),
) -> list[schemas.ItemDetailedSchema]:
    added_items = queries.add_items(
        items=[schemas.ItemBaseSchema(name=item.name, number=item.number, is_valid=item.is_valid) for item in items]
    )
    detailed_items = []
    for db_item, input_item in zip(added_items, items):
        full_item_data = {
            **db_item,
            "description": input_item.description,
            "tags": input_item.tags,
            "external_id": input_item.external_id,
        }
        if client_type == schemas.ClientType.httpx:
            detailed_items.append(external_httpx_client.create_item(item_data=full_item_data))
        else:
            detailed_items.append(external_requests_client.create_item(item_data=full_item_data))
    return detailed_items


@app.patch(
    "/items/{client_type}/detailed/{item_id}",
    summary="Update an item with external service call",
    status_code=200,
    response_model=schemas.ItemDetailedSchema,
)
def update_item_detailed(
    client_type: schemas.ClientType,
    item_id: int,
    update_data: schemas.ItemDetailedBaseSchema = Body(
        ...,
        embed=True,
    ),
) -> schemas.ItemDetailedSchema:
    if queries.get_item(item_id=item_id) is None:
        raise HTTPException(status_code=404, detail="Item not found")

    item = queries.update_item(
        item_id=item_id,
        update_data=schemas.ItemBaseSchema(name=update_data.name, number=update_data.number, is_valid=update_data.is_valid),
    )
    full_item_data = {
        **item,
        "description": update_data.description,
        "tags": update_data.tags,
        "external_id": update_data.external_id,
    }
    if client_type == schemas.ClientType.httpx:
        return external_httpx_client.update_item(item_id=item_id, item_data=full_item_data)
    else:
        return external_requests_client.update_item(item_id=item_id, item_data=full_item_data)


@app.delete(
    "/items/{client_type}/detailed/{item_id}",
    summary="Delete an item with external service call",
    status_code=204,
)
def delete_item_detailed(
    client_type: schemas.ClientType,
    item_id: int,
) -> None:
    if queries.get_item(item_id=item_id) is None:
        raise HTTPException(status_code=404, detail="Item not found")

    queries.delete_item(item_id=item_id)
    if client_type == schemas.ClientType.httpx:
        external_httpx_client.delete_item(item_id=item_id)
    else:
        external_requests_client.delete_item(item_id=item_id)
