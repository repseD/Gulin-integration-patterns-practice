import httpx

from app.config import WAREHOUSE_BASE_URL, WAREHOUSE_TIMEOUT


class WarehouseError(Exception):
    pass


async def check_availability(sku: str, quantity: int) -> bool:
    url = f"{WAREHOUSE_BASE_URL}/v1/parts/{sku}/availability"
    try:
        async with httpx.AsyncClient(timeout=WAREHOUSE_TIMEOUT) as client:
            response = await client.get(url, params={"quantity": quantity})
    except httpx.TimeoutException:
        raise WarehouseError("склад не ответил вовремя")
    except httpx.HTTPError:
        raise WarehouseError("склад недоступен")

    if response.status_code == 200:
        try:
            return bool(response.json()["available"])
        except (ValueError, KeyError):
            raise WarehouseError("некорректный ответ склада")
    if response.status_code == 404:
        raise LookupError(sku)
    if response.status_code == 400:
        raise ValueError("некорректный запрос к складу")
    raise WarehouseError(f"склад вернул {response.status_code}")
