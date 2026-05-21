import json
import re
import typing as tp
from collections import defaultdict

import pytest

from core.settings import settings as app_settings


class ExternalServiceRequestsMock:
    base_url = app_settings.EXTERNAL_SERVICE_URL

    get_items_rexp = re.compile(base_url + r"/items/?$")
    item_rexp = re.compile(base_url + r"/items/([^/]+)/?$")

    def __init__(self, requests_mock):
        self.requests_mock = requests_mock
        self.items: tp.Dict[int, dict] = defaultdict(dict)

        requests_mock.get(self.get_items_rexp, json=self.get_items)
        requests_mock.get(self.item_rexp, json=self.get_item)
        requests_mock.post(self.get_items_rexp, json=self.create_item)
        requests_mock.patch(self.item_rexp, json=self.update_item)
        requests_mock.delete(self.item_rexp, json=self.delete_item)

    def add_item(self, item_id: int, item_data: dict):
        self.items[item_id] = item_data

    def get_items(self, request, context):
        context.status_code = 200
        return list(self.items.values())

    def get_item(self, request, context):
        (item_id,) = self.item_rexp.match(request.url).groups()
        item_id = int(item_id)

        if item_id not in self.items:
            context.status_code = 404
            return {"detail": f"Item {item_id} does not exist"}

        context.status_code = 200
        return self.items[item_id]

    def create_item(self, request, context):
        item_data = json.loads(request.body)
        self.items[item_data["id"]] = item_data
        context.status_code = 200
        return item_data

    def update_item(self, request, context):
        (item_id,) = self.item_rexp.match(request.url).groups()
        item_id = int(item_id)

        if item_id not in self.items:
            context.status_code = 404
            return {"detail": f"Item {item_id} does not exist"}

        self.items[item_id].update(json.loads(request.body))
        context.status_code = 200
        return self.items[item_id]

    def delete_item(self, request, context):
        (item_id,) = self.item_rexp.match(request.url).groups()
        item_id = int(item_id)

        if item_id not in self.items:
            context.status_code = 404
            return {"detail": f"Item {item_id} does not exist"}

        self.items.pop(item_id)
        context.status_code = 200
        return {"status": "success"}


@pytest.fixture
def external_service_requests_mock(requests_mock):
    return ExternalServiceRequestsMock(requests_mock=requests_mock)
