# checkout-api

Handles cart -> order for the Fernbrook Outdoor (fictional) web store.

## Endpoints
- POST /cart/items        add item to cart
- GET  /cart              view cart
- POST /checkout          create order + charge card via PayBridge (fictional payment provider)
- GET  /orders/{id}       order status

## Dependencies
- Postgres (orders, carts)
- Redis (cart cache, sessions)
- PayBridge card API — contractual SLA 99.9% monthly availability
- inventory-svc (internal, gRPC)

## Traffic
Peak ~180 req/s on GET /cart, ~12 req/s on POST /checkout (Black Friday ~4x).

## Targets
Product has asked for 99.99% availability on checkout.

## Metrics
We emit `http_requests_total{route, status, user_id}` and `http_request_duration_seconds` histograms from the app.
Logs: JSON to stdout, shipped to the log store, retained 30 days, everything at DEBUG in prod currently.
No tracing yet.
