# Search spike: Jonas, 9-20 Nov 2026 (rough)

## Where we are today

- Search = Postgres ILIKE over title + description. Yes, really.
- 12 Nov: added a pg_trgm GIN index on title as a stopgap. p95 went from 4.2 s (week of 2 Nov) to 2.4 s (week of 16 Nov, same dashboard). Description is still unindexed; that's most of what's left.
- Postgres 15, single primary + 1 read replica, managed (RDS). Search runs on the replica.

## What I tried

a) Elasticsearch 8 in docker on my laptop with a 200k listing sample. Swedish analyzer + decompounder. Queries felt instant. Did NOT load test, no p95 number, and the sample is about 10% of the data.

b) Postgres full-text (tsvector, 'swedish' config) + pg_trgm for typos, on a copy of the replica with all 1.9M listings. p95 over 5,000 replayed real queries: 310 ms. No decompounding out of the box ("barnvagnsdel" doesn't match "barnvagn").

c) Managed search (hosted vendor). Asked for a quote on 13 Nov. No number back yet.

## Zero results: looked at why

Pulled 400 random zero-result searches from the week of 9 Nov and went through them by hand with Maja from support:

- 232: we simply have nothing like it listed (specific car parts, a brand nobody is selling right now)
- 96: typo or compound-word miss; a matching listing existed
- 72: other (filters too narrow, junk, searching for a username)

Total 400.

## Syncing

Whatever we pick outside Postgres needs listings synced: new, edited, sold. Sold must vanish from search fast: sold items showing up is complaint #2 after "search is slow".

## Misc

- We are 2 backend (me, Farid) + Elsa. No on-call rota at night.
- Farid is on parental leave 1 Feb - 30 April.

---
Footnote, from the 6 Nov planning meeting (Henrik, CTO): no new stateful infrastructure that we operate ourselves until the platform engineer starts. Offer signed, start date 1 March 2027. Managed services are OK if the cost is approved.
