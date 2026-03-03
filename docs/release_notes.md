# Release notes

## Snowflake SSO/Authenticator Support

Added support for the optional `authenticator` parameter in Snowflake connection configuration. This enables teams to use external authentication methods such as browser-based SSO flows without requiring hardcoded username and password credentials.

When an `authenticator` is provided (e.g., `externalbrowser`), the `user` and `password` fields become optional. For backward compatibility, when no `authenticator` is specified, both `user` and `password` remain required.

