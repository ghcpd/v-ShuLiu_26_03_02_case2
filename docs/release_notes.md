# Release notes

- **Snowflake connection enhancements**: Added an optional ``authenticator`` field to ``SnowflakeConnectionConfig``
  for SSO/browser-based authentication (e.g. ``externalbrowser``). When set, ``user`` and ``password``
  are no longer required; configuration still enforces credentials when ``authenticator`` is absent.