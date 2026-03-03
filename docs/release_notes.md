# Release notes

## Unreleased

- Added `authenticator` support to the Snowflake connection configuration so SSO/browser-based auth flows (e.g. `externalbrowser`) can be used without requiring a username/password.
- Fixed the dbt profile loader to return only the configured default target instead of all defined targets.
