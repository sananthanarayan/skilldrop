# Brief: fix search

From: Elsa Nyberg (Product), Vindsfynd        17 Nov 2026
For: eng review, Wednesday 9 December

Search is our worst-rated feature (app store reviews, support tickets). Two problems:

1. It's slow. p95 for a search is 4.2 s.
2. Too many searches come back empty. 18% of searches return zero results. People search "barnvagn bugaboo", get nothing, and leave.

Goal for Q1 2027:

- p95 under 800 ms
- zero-result rate under 5%

Proposal: move search to Elasticsearch. Everyone uses it, it handles Swedish compound words and typos, and Jonas has already run a spike. I'd like a design doc for the review that recommends this so we can start in January.

Scale: 1.9M live listings, about 340,000 searches a day.

Please keep it to about two pages. Half the room won't read more.
