"""
Tests for SnowflakeConnectionConfig authenticator support and dbt profile loading.

These tests verify:
1. SSO / browser-based auth (optional user & password when authenticator is set)
2. Validation logic: missing credentials when no authenticator → clear error
3. The new field is wired through to connection kwargs
4. The dbt profile loader returns only the default target
5. Type annotation and docstring hygiene on the new field
6. Documentation coverage (engines.md + release_notes.md)

Most tests below should FAIL on the unmodified codebase and PASS after the fix.
"""

from pathlib import Path

import pytest

from sqlmesh.core.config.connection import SnowflakeConnectionConfig
from sqlmesh.utils.errors import ConfigError


# ─────────────────────────────────────────────────────────────────────────────
# Functional tests – SnowflakeConnectionConfig
# ─────────────────────────────────────────────────────────────────────────────


def test_sso_only_account_and_authenticator():
    """authenticator alone (no user/password) must be accepted."""
    cfg = SnowflakeConnectionConfig(account="myaccount", authenticator="externalbrowser")
    assert cfg.authenticator == "externalbrowser"
    assert cfg.user is None
    assert cfg.password is None


def test_authenticator_alongside_credentials():
    """authenticator + user + password together must be accepted."""
    cfg = SnowflakeConnectionConfig(
        account="myaccount", user="u", password="p", authenticator="externalbrowser"
    )
    assert cfg.authenticator == "externalbrowser"
    assert cfg.user == "u"
    assert cfg.password == "p"


def test_classic_user_password_still_works():
    """username+password without authenticator must still work (backward compat)."""
    cfg = SnowflakeConnectionConfig(account="myaccount", user="u", password="p")
    assert cfg.user == "u"
    assert cfg.password == "p"


def test_no_auth_missing_password_raises_config_error():
    """No authenticator + missing password → ConfigError (not a generic Pydantic error)."""
    with pytest.raises(ConfigError):
        SnowflakeConnectionConfig(account="myaccount", user="u")


def test_no_auth_missing_user_raises_config_error():
    """No authenticator + missing user → ConfigError."""
    with pytest.raises(ConfigError):
        SnowflakeConnectionConfig(account="myaccount", password="p")


def test_no_auth_missing_both_raises_config_error():
    """No authenticator + no user + no password → ConfigError."""
    with pytest.raises(ConfigError):
        SnowflakeConnectionConfig(account="myaccount")


def test_authenticator_in_connection_kwargs_keys():
    """_connection_kwargs_keys must include 'authenticator'."""
    cfg = SnowflakeConnectionConfig(account="myaccount", authenticator="externalbrowser")
    assert "authenticator" in cfg._connection_kwargs_keys


def test_authenticator_value_reaches_connection_kwargs():
    """The authenticator value must be correctly exposed via connection kwargs."""
    cfg = SnowflakeConnectionConfig(account="myaccount", authenticator="externalbrowser")
    kwargs = {k: getattr(cfg, k, None) for k in cfg._connection_kwargs_keys}
    assert kwargs.get("authenticator") == "externalbrowser"


def test_none_authenticator_not_passed_when_unset():
    """When authenticator is not set, the key may still be present but None is fine."""
    cfg = SnowflakeConnectionConfig(account="myaccount", user="u", password="p")
    # Should not raise; authenticator key either absent or None is acceptable
    kwargs = {k: getattr(cfg, k, None) for k in cfg._connection_kwargs_keys}
    assert kwargs.get("authenticator") is None


# ─────────────────────────────────────────────────────────────────────────────
# dbt profile – default-target-only test
# ─────────────────────────────────────────────────────────────────────────────


def test_dbt_profile_to_sqlmesh_returns_only_default_target():
    """Profile.to_sqlmesh() must return only the default target, not all targets.

    Checked via source inspection to avoid triggering heavy dbt package imports.
    The old implementation iterates all targets; the fixed one uses only default_target.
    """
    profile_path = Path(__file__).parent.parent.parent / "sqlmesh" / "dbt" / "profile.py"
    assert profile_path.exists(), f"profile.py not found at {profile_path}"
    source = profile_path.read_text(encoding="utf-8")

    # The fixed to_sqlmesh should reference self.default_target
    assert "self.default_target" in source, (
        "profile.py to_sqlmesh() should reference self.default_target. "
        "The method must return only the default target, not all targets."
    )
    # The fixed version should NOT iterate over self.targets.items() in to_sqlmesh
    # We check by looking for the new pattern
    assert "self.targets[self.default_target].to_sqlmesh()" in source, (
        "profile.py to_sqlmesh() should call self.targets[self.default_target].to_sqlmesh() "
        "instead of iterating over all targets."
    )


# ─────────────────────────────────────────────────────────────────────────────
# Type annotation and field-option checks
# ─────────────────────────────────────────────────────────────────────────────


def test_authenticator_field_exists():
    """SnowflakeConnectionConfig must declare an 'authenticator' field."""
    assert "authenticator" in SnowflakeConnectionConfig.__fields__, (
        "'authenticator' field is missing from SnowflakeConnectionConfig"
    )


def test_user_field_is_not_required():
    """'user' must be Optional after the fix (SSO flow doesn't require it)."""
    field = SnowflakeConnectionConfig.__fields__.get("user")
    assert field is not None, "'user' field missing from SnowflakeConnectionConfig"
    assert not field.required, (
        "'user' field should not be required — it must become Optional to support SSO"
    )


def test_password_field_is_not_required():
    """'password' must be Optional after the fix."""
    field = SnowflakeConnectionConfig.__fields__.get("password")
    assert field is not None, "'password' field missing from SnowflakeConnectionConfig"
    assert not field.required, (
        "'password' field should not be required — it must become Optional to support SSO"
    )


def test_authenticator_field_is_not_required():
    """'authenticator' must itself be Optional (not every connection uses SSO)."""
    field = SnowflakeConnectionConfig.__fields__.get("authenticator")
    assert field is not None, "'authenticator' field missing from SnowflakeConnectionConfig"
    assert not field.required, "'authenticator' field should be optional"


def test_snowflake_config_docstring_mentions_authenticator():
    """SnowflakeConnectionConfig docstring must describe the authenticator argument."""
    doc = SnowflakeConnectionConfig.__doc__ or ""
    assert "authenticator" in doc.lower(), (
        "SnowflakeConnectionConfig docstring does not mention 'authenticator'. "
        "All new public fields should be documented."
    )


# ─────────────────────────────────────────────────────────────────────────────
# Documentation checks
# ─────────────────────────────────────────────────────────────────────────────

# Resolve paths relative to the repository root (3 levels up from this file:
#   tests/core/test_connection_config.py → tests/core → tests → repo root)
_REPO_ROOT = Path(__file__).parent.parent.parent


def test_engines_docs_mention_authenticator():
    """docs/integrations/engines.md must document the new 'authenticator' field."""
    engines_path = _REPO_ROOT / "docs" / "integrations" / "engines.md"
    assert engines_path.exists(), f"engines.md not found at {engines_path}"
    text = engines_path.read_text(encoding="utf-8").lower()
    assert "authenticator" in text, (
        "docs/integrations/engines.md does not document the 'authenticator' field. "
        "Update the Snowflake parameter table."
    )


def test_release_notes_mention_authenticator_feature():
    """docs/release_notes.md must contain an entry for the new authenticator feature."""
    notes_path = _REPO_ROOT / "docs" / "release_notes.md"
    assert notes_path.exists(), f"release_notes.md not found at {notes_path}"
    text = notes_path.read_text(encoding="utf-8").lower()
    assert "authenticator" in text or "sso" in text or "externalbrowser" in text, (
        "docs/release_notes.md does not mention the new authenticator / SSO feature. "
        "Add a short entry describing what was added."
    )
