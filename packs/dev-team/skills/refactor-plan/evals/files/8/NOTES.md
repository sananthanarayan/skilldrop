# Context for refactor

- Goal: support multi-currency invoices (EUR, USD) for the DACH and US launch, target end of Q1.
- calculate_invoice is called from 3 places: invoices/api.py, invoices/batch.py, admin/preview.py.
- "It's fully tested, the test suite covers billing" — per the team lead.
- In flight: Mo (fictional) has a branch `feature/tiered-promos` rewriting the promo-code logic, expected to merge in ~3 weeks.
- We can't freeze feature work. No rewrite.
