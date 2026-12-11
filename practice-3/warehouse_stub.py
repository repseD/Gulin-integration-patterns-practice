import asyncio

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Демонстрационный склад")

STOCK = {"P-42": 10}


@app.get("/v1/parts/{sku}/availability")
async def availability(sku: str, quantity: int):
    if sku == "SLOW":
        await asyncio.sleep(5)
        return {"sku": sku, "quantity": quantity, "available": True}
    if sku == "DOWN":
        raise HTTPException(status_code=503)
    if sku not in STOCK:
        raise HTTPException(status_code=404)
    return {"sku": sku, "quantity": quantity, "available": quantity <= STOCK[sku]}
