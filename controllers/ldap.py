"""
    This controller handles LDAP operations.
"""
import logging
import logging.config
from inspect import currentframe

from ldap3 import Connection, Server, SUBTREE
from ldap3.core.exceptions import LDAPInvalidCredentialsResult
from ldap3.utils.conv import escape_filter_chars

from classes import Settings
from constants import (STARTING_AT, ENDING_AT, LDAP_AUTH_SUCCESS,
                       LDAP_AUTH_FAILED, LDAP_CONNECTION_ERROR)
from utils import configure_logging

_set = Settings()
log = logging.getLogger(__name__)
logging.config.dictConfig(configure_logging())


class LDAPInfrastructureError(Exception):
    """
        Raised when LDAP infrastructure operations fail.
    """


def get_ldap_connection() -> Connection:
    """
        Create and bind an LDAP service connection.
    :return: LDAP service connection
    """
    log.info(STARTING_AT, currentframe().f_code.co_name)
    try:
        server = Server(
            host=_set.ldap_server,
            port=int(_set.ldap_port),
            use_ssl=_set.ldap_use_ssl
        )
        connection = Connection(
            server=server,
            user=_set.ldap_bind_dn,
            password=_set.ldap_bind_password,
            auto_bind=True
        )
        log.info(ENDING_AT, currentframe().f_code.co_name)
        return connection
    except Exception as ex:
        log.error(LDAP_CONNECTION_ERROR, str(ex))
        raise


def validate_ldap_user(username: str, password: str) -> bool:
    """
        Validate user credentials against LDAP server.
    :param username:
    :param password:
    :return: True when authentication succeeds, False when credentials are invalid
    :raises LDAPInfrastructureError: when LDAP infra operations fail
    """
    log.info(STARTING_AT, currentframe().f_code.co_name)
    service_connection = None
    try:
        service_connection = get_ldap_connection()
        escaped_username = escape_filter_chars(username)
        search_filter = _set.ldap_user_search_filter.format(username=escaped_username)
        service_connection.search(
            search_base=_set.ldap_base_dn,
            search_filter=search_filter,
            search_scope=SUBTREE
        )

        if not service_connection.entries:
            log.info(LDAP_AUTH_FAILED, username)
            return False

        user_dn = service_connection.entries[0].entry_dn

        try:
            user_connection = Connection(
                server=service_connection.server,
                user=user_dn,
                password=password,
                auto_bind=True
            )
            user_connection.unbind()
            log.info(LDAP_AUTH_SUCCESS, username)
            return True
        except LDAPInvalidCredentialsResult:
            log.info(LDAP_AUTH_FAILED, username)
            return False
        except Exception as ex:
            log.error(LDAP_CONNECTION_ERROR, str(ex))
            raise LDAPInfrastructureError(str(ex)) from ex
    except LDAPInfrastructureError:
        raise
    except Exception as ex:
        log.error(LDAP_CONNECTION_ERROR, str(ex))
        raise LDAPInfrastructureError(str(ex)) from ex
    finally:
        if service_connection and service_connection.bound:
            service_connection.unbind()
        log.info(ENDING_AT, currentframe().f_code.co_name)
