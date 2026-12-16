# orders-api

A small HTTP service that stores orders. Callers authenticate with a bearer token issued by the shared `authsdk` library.

| Route | Scope |
| --- | --- |
| `GET /health` | none |
| `GET /orders` | `orders:read` |
| `POST /orders` | `orders:write` |

## Run

```
pip install -r requirements.txt
AUTH_SECRET=dev-secret flask --app orders.app:create_app run
```

## Test

```
pytest -q
```
