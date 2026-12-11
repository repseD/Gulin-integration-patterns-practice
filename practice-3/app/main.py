from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from app.warehouse import WarehouseError, check_availability

app = FastAPI(title="Сервис заявок")

REQUESTS = {
    "REQ-1": {
        "id": "REQ-1",
        "sku": "P-42",
        "quantity": 3,
        "status": "new",
        "created_at": "2026-12-11T10:00:00Z",
    }
}


class AvailabilityResponse(BaseModel):
    sku: str
    quantity: int
    available: bool | None
    status: str
    message: str


@app.get("/requests/{request_id}")
async def get_request(request_id: str):
    request = REQUESTS.get(request_id)
    if request is None:
        raise HTTPException(status_code=404, detail="заявка не найдена")
    return request


@app.get("/parts/{sku}/availability", response_model=AvailabilityResponse)
async def availability(sku: str, quantity: int = Query(gt=0)):
    try:
        available = await check_availability(sku, quantity)
    except LookupError:
        raise HTTPException(status_code=404, detail="неизвестный артикул")
    except ValueError:
        raise HTTPException(status_code=400, detail="некорректный запрос")
    except WarehouseError:
        return AvailabilityResponse(
            sku=sku,
            quantity=quantity,
            available=None,
            status="unknown",
            message="наличие неизвестно: склад временно недоступен",
        )

    if available:
        return AvailabilityResponse(
            sku=sku,
            quantity=quantity,
            available=True,
            status="available",
            message="запчастей достаточно",
        )
    return AvailabilityResponse(
        sku=sku,
        quantity=quantity,
        available=False,
        status="unavailable",
        message="запчастей не хватает",
    )
