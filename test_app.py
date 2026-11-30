import asyncio

import allure
import aiohttp
import pytest
import pytest_asyncio
from aiohttp import web
from aiohttp.test_utils import TestServer

from app import get_json


@pytest_asyncio.fixture
async def event_loop():
    """Цикл событий, в котором выполняется тест."""
    yield asyncio.get_running_loop()


@pytest_asyncio.fixture
async def base_url(event_loop):
    """Локальный сервер, имитирующий внешний API."""

    async def users(request):
        return web.json_response({"users": ["alice", "bob"]})

    async def item(request):
        return web.json_response({"id": int(request.match_info["id"])})

    async def empty(request):
        return web.json_response({})

    app = web.Application()
    app.router.add_get("/users", users)
    app.router.add_get("/items/{id}", item)
    app.router.add_get("/empty", empty)

    server = TestServer(app)
    await server.start_server()
    yield str(server.make_url("/"))
    await server.close()


@allure.feature("get_json")
@allure.story("Успешные запросы")
@allure.title("Список пользователей")
@allure.description("get_json возвращает корректный JSON для /users")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("api", "smoke")
@pytest.mark.asyncio
async def test_get_users(event_loop, base_url):
    data = await get_json(base_url + "users")
    allure.attach(str(data), name="response", attachment_type=allure.attachment_type.TEXT)
    assert data == {"users": ["alice", "bob"]}


@allure.feature("get_json")
@allure.story("Успешные запросы")
@allure.title("Параметризованный URL")
@allure.description("get_json возвращает JSON для разных URL с параметром")
@allure.severity(allure.severity_level.NORMAL)
@allure.tag("api")
@pytest.mark.asyncio
@pytest.mark.parametrize("item_id", [1, 42, 999])
async def test_get_item(event_loop, base_url, item_id):
    assert await get_json(f"{base_url}items/{item_id}") == {"id": item_id}


@allure.feature("get_json")
@allure.story("Успешные запросы")
@allure.title("Пустой JSON")
@allure.description("get_json корректно обрабатывает пустой объект")
@allure.severity(allure.severity_level.MINOR)
@allure.tag("api", "edge")
@pytest.mark.asyncio
async def test_get_empty(event_loop, base_url):
    assert await get_json(base_url + "empty") == {}


@allure.feature("get_json")
@allure.story("Ошибки")
@allure.title("404 вызывает исключение")
@allure.description("Несуществующий URL приводит к ClientResponseError со статусом 404")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("api", "negative")
@pytest.mark.asyncio
async def test_get_not_found(event_loop, base_url):
    with pytest.raises(aiohttp.ClientResponseError) as exc:
        await get_json(base_url + "missing")
    assert exc.value.status == 404
