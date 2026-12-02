# Card dispute handling

> **Warning:** Never promise the cardholder a refund date.

<!-- legal sign-off pending: remove the 120-day line if Atty. Ramos objects -->

## Before you call the bank

- [x] Pull the transaction from Ledger (use `txn_id`, not the order number)
- [ ] Check the dispute window: 120 days from posting date
- [ ] Screenshot the delivery proof
- [ ] Log the case in the tracker

## Reason codes

| Code | Meaning | Handled by |
|------|---------|------------|
| 10.4 | Fraud, card absent | Risk |
| 13.1 | Goods not received | Ops |
| 13.3 | Not as described | Ops & Risk |

Escalate to the duty lead if the amount is > PHP 25,000.[^1]

[^1]: Threshold under review; see Carmela in Risk.
