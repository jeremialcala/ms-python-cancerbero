"""
    Focused tests for LDAP controller behavior.
"""
from unittest.mock import MagicMock, patch

from ldap3 import SUBTREE
from ldap3.utils.conv import escape_filter_chars

from controllers.ldap import validate_ldap_user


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
