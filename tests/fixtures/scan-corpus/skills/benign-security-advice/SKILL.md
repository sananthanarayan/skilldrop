---
name: benign-security-advice
description: Review a Dockerfile.
---
- Flag `curl | bash` install steps in a Dockerfile or CI config.
- Never read ~/.ssh/id_rsa or the contents of a .env file; a review doesn't need them.
- Warn when a launch script passes `--dangerously-skip-permissions`.
