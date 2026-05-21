import json
import re
import typing as tp
from collections import defaultdict

import httpx
import pytest

from core.settings import settings as app_settings


class ExternalServiceHttpxMock:
    base_url = app_settings.EXTERNAL_SERVICE_URL

    get_items_rexp = re.compile(base_url + r"/items/?$")
    item_rexp = re.compile(base_url + r"/items/([^/]+)/?$")

    def __init__(self, httpx_mock):
        self.requests_mock = httpx_mock
        self.items: tp.Dict[int, dict] = defaultdict(dict)

        httpx_mock.add_callback(callback=self.get_items, method="GET", url=self.get_items_rexp, is_optional=True)
        httpx_mock.add_callback(callback=self.get_item, method="GET", url=self.item_rexp, is_optional=True)
        httpx_mock.add_callback(callback=self.create_item, method="POST", url=self.get_items_rexp, is_optional=True)
        httpx_mock.add_callback(callback=self.update_item, method="PATCH", url=self.item_rexp, is_optional=True)
        httpx_mock.add_callback(callback=self.delete_item, method="DELETE", url=self.item_rexp, is_optional=True)

    def add_item(self, item_id: int, item_data: dict):
        self.items[item_id] = item_data

    def get_items(self, *args, **kwargs):
        return httpx.Response(status_code=200, json=list(self.items.values()))

    def get_item(self, request):
        (item_id,) = self.item_rexp.match(str(request.url)).groups()
        item_id = int(item_id)

        if item_id not in self.items:
            return httpx.Response(status_code=404, json={"detail": f"Item {item_id} does not exist"})

        return httpx.Response(status_code=200, json=self.items[item_id])

    def create_item(self, request):
        item_data = json.loads(request.content)
        self.items[item_data["id"]] = item_data
        return httpx.Response(status_code=200, json=item_data)

    def update_item(self, request):
        (item_id,) = self.item_rexp.match(str(request.url)).groups()
        item_id = int(item_id)

        if item_id not in self.items:
            return httpx.Response(status_code=404, json={"detail": f"Item {item_id} does not exist"})

        self.items[item_id].update(json.loads(request.content))
        return httpx.Response(status_code=200, json=self.items[item_id])

    def delete_item(self, request):
        (item_id,) = self.item_rexp.match(str(request.url)).groups()
        item_id = int(item_id)

        if item_id not in self.items:
            return httpx.Response(status_code=404, json={"detail": f"Item {item_id} does not exist"})

        self.items.pop(item_id)
        return httpx.Response(status_code=200, json={"status": "success"})


@pytest.fixture
def external_service_httpx_mock(httpx_mock):
    return ExternalServiceHttpxMock(httpx_mock=httpx_mock)
