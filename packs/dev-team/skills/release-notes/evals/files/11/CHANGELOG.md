# Changelog

All notable changes to this project are documented here. This project follows Semantic Versioning.

## [2.4.0] - 2026-09-14

### Added
- `Client.stream()` for iterating over chunked responses.

### Fixed
- Retries no longer resend a request body that was a consumed generator.

## [2.3.1] - 2026-07-02

### Fixed
- `proxy=` argument was ignored when `verify=False`.
