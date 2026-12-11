import os

WAREHOUSE_BASE_URL = os.getenv("WAREHOUSE_BASE_URL", "http://localhost:8000")
WAREHOUSE_TIMEOUT = float(os.getenv("WAREHOUSE_TIMEOUT", "2.0"))
