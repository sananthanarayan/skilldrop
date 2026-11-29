## Merged since 2.4.0

- #412 Rename `timeout` kwarg to `timeout_ms` on Client and all request methods; old `timeout` removed (it was in seconds, new one is milliseconds) - @dev-amara
- #415 Add `Client.close()` and context-manager support (`with Client() as c:`) - @dev-joon
- #417 Improve performance of the header parser - @dev-amara
- #418 Bump pytest to 8.3 in dev deps - @dependabot
- #420 Fix: `raise_for_status()` raised on 304 Not Modified - @dev-li
- #421 Internal: move test fixtures into conftest.py - @dev-joon
- #423 Docs: fix typo in README - @dev-li
