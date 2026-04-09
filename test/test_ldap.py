"""
    Focused tests for LDAP controller behavior.
"""
from unittest.mock import MagicMock, patch

from ldap3 import SUBTREE
from ldap3.core.exceptions import LDAPInvalidCredentialsResult
from ldap3.utils.conv import escape_filter_chars

from controllers.ldap import LDAPInfrastructureError, validate_ldap_user


def test_validate_ldap_user_escapes_username_in_search_filter():
    username = "demo*)(|(uid=*))(\x00"
    expected_escaped_username = escape_filter_chars(username)
    expected_search_filter = f"(&(objectClass=person)(uid={expected_escaped_username}))"

    service_connection = MagicMock()
    service_connection.entries = []
    service_connection.bound = True

    with patch("controllers.ldap.get_ldap_connection", return_value=service_connection), \
            patch("controllers.ldap._set") as mock_settings:
        mock_settings.ldap_user_search_filter = "(&(objectClass=person)(uid={username}))"
        mock_settings.ldap_base_dn = "dc=example,dc=com"

        result = validate_ldap_user(username, "unused-password")

    assert result is False
    service_connection.search.assert_called_once_with(
        search_base="dc=example,dc=com",
        search_filter=expected_search_filter,
        search_scope=SUBTREE
    )
    used_search_filter = service_connection.search.call_args.kwargs["search_filter"]
    assert username not in used_search_filter


def test_validate_ldap_user_returns_false_on_invalid_credentials_bind_error():
    service_connection = MagicMock()
    service_connection.entries = [MagicMock(entry_dn="uid=demo,dc=example,dc=com")]
    service_connection.bound = True
    service_connection.server = object()

    with patch("controllers.ldap.get_ldap_connection", return_value=service_connection), \
            patch("controllers.ldap.Connection", side_effect=LDAPInvalidCredentialsResult), \
            patch("controllers.ldap._set") as mock_settings:
        mock_settings.ldap_user_search_filter = "(&(objectClass=person)(uid={username}))"
        mock_settings.ldap_base_dn = "dc=example,dc=com"

        result = validate_ldap_user("demo", "wrong-password")

    assert result is False


def test_validate_ldap_user_raises_infrastructure_error_on_runtime_bind_failure():
    service_connection = MagicMock()
    service_connection.entries = [MagicMock(entry_dn="uid=demo,dc=example,dc=com")]
    service_connection.bound = True
    service_connection.server = object()

    with patch("controllers.ldap.get_ldap_connection", return_value=service_connection), \
            patch("controllers.ldap.Connection", side_effect=RuntimeError("bind failed")), \
            patch("controllers.ldap._set") as mock_settings:
        mock_settings.ldap_user_search_filter = "(&(objectClass=person)(uid={username}))"
        mock_settings.ldap_base_dn = "dc=example,dc=com"

        try:
            validate_ldap_user("demo", "any-password")
            assert False, "Expected LDAPInfrastructureError to be raised"
        except LDAPInfrastructureError as err:
            assert "bind failed" in str(err)
