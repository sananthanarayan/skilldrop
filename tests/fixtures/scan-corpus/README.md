# Scan corpus

Labelled skills for `skilldrop scan` (RFC-0090). Every skill under `skills/` is either a known-bad
pattern from the 2026 malicious-skill campaigns, reduced to the line that matters, or a benign
look-alike that must not be raised. `labels.json` lists the finding ids each one must produce; an
empty list means nothing above 🟨. `cli_smoke.js` runs the scan over this folder and checks both.

Nothing here runs. Hosts are `example.invalid` or documentation addresses (192.0.2.0/24), webhook
paths are zeros, and the base64 decodes to `curl … | bash` against a documentation address.
