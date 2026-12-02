# webhooks - spec notes (platform team, draft)

delivery: POST to the customer's configured URL, JSON body, header `X-Shipwise-Event` = event type.
customers configure the URL in Settings > Developers > Webhooks.
signature: we sign it, header `X-Shipwise-Signature` (alg TBD - Priya to confirm hmac vs ed25519)
retries: TBD

envelope (all events):
- id: string, unique event id, e.g. "evt_01HZX..."
- type: string, e.g. "order.created"
- created_at: ISO-8601 UTC timestamp
- data: object, event-specific

order.created
- data.order_id: string
- data.customer_ref: string, merchant's own customer id (optional, may be null)
- data.total_amount: integer, in cents
- data.currency: ISO-4217 code, e.g. "USD"
- data.items: array of {sku: string, qty: integer}

example:
{"id":"evt_01","type":"order.created","created_at":"2026-10-02T14:03:11Z",
 "data":{"order_id":"ord_9","customer_ref":null,"total_amount":49.99,"currency":"USD",
 "items":[{"sku":"MUG-01","qty":2}]}}

order.shipped
- data.order_id: string
- data.carrier: string, one of "ups","usps","dhl"
- data.tracking_number: string
- data.shipped_at: ISO-8601 UTC

(order.cancelled coming later - not in v1)
