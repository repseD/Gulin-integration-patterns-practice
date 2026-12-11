# Сервис заявок

Две операции:

- `GET /parts/{sku}/availability?quantity=3` — проверка наличия запчастей на складе.
- `GET /requests/{request_id}` — просмотр заявки по номеру (`REQ-1` уже лежит в памяти).

Склад опрашивается по контракту `GET /v1/parts/{sku}/availability?quantity=N`.

## Запуск

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

$env:WAREHOUSE_BASE_URL = "http://localhost:8000"
$env:WAREHOUSE_TIMEOUT = "2.0"
uvicorn app.main:app --reload --port 8001
```

Сервис заявок запускается на `http://localhost:8001`, склад — на `http://localhost:8000`.
Настройки клиента склада берутся из переменных окружения, пример — в `settings.example.env`.

## Демонстрационный склад

Для локальной проверки есть `warehouse_stub.py`. Запустите его в отдельном терминале:

```powershell
uvicorn warehouse_stub:app --port 8000
```

Сценарии склада:

- `P-42` — остаток 10, поэтому `quantity=3` даёт `available: true`, а `quantity=100` — `false`;
- `UNKNOWN` — `404`;
- `DOWN` — `503`;
- `SLOW` — ответ через 5 секунд, сервис заявок завершится по таймауту.

## Ответы проверки наличия

| Ситуация | Ответ сервиса |
| --- | --- |
| Склад: `200`, `available: true` | `200`, `status: "available"` |
| Склад: `200`, `available: false` | `200`, `status: "unavailable"` |
| Склад: `404` | `404`, неизвестный артикул |
| Склад: `400` | `400`, некорректный запрос |
| Склад: `503`, таймаут или нет связи | `200`, `available: null`, `status: "unknown"` |

Пользователь ждёт склад не дольше `WAREHOUSE_TIMEOUT` (по умолчанию 2 секунды).
Просмотр заявки при этом доступен: обработчики асинхронные, ожидание склада не блокирует сервис.
