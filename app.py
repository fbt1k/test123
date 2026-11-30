import aiohttp


async def get_json(url):
    """Выполняет асинхронный GET-запрос и возвращает JSON-ответ сервера."""
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            response.raise_for_status()
            return await response.json()
