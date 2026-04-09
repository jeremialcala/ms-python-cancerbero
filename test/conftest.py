"""
    Hermetic test environment setup.
"""
import os


def _set_default_env(name: str, value: str) -> None:
    os.environ.setdefault(name, value)


_set_default_env("NATIONAL_ID_URL", "http://localhost/mock")
_set_default_env("SERVICE_NAME", "ms-python-cancerbero-test")
_set_default_env("DB_NAME", "test_db")
_set_default_env("DB_HOST", "localhost")
_set_default_env("DB_USERNAME", "test_user")
_set_default_env("DB_PASSWORD", "test_password")
_set_default_env("QMS_SERVER", "localhost")
_set_default_env("QMS_PORT", "5672")
_set_default_env("QMS_USER", "guest")
_set_default_env("QMS_PASSWORD", "guest")
_set_default_env("QUEUE_NAME", "users")
_set_default_env("AMQP_EXCHANGE", "test-exchange")
_set_default_env("AMQP_ROUTING_KEY", "test.key")
_set_default_env("KEY_SIZE", "2048")
_set_default_env("PRIVATE_KEY_FILENAME", "test_private.pem")
_set_default_env("PUBLIC_KEY_FILENAME", "test_public.pem")
_set_default_env("ENVIRONMENT", "test")
_set_default_env("VERSION", "0.0.0-test")
_set_default_env("ENTITY_SCHEMA", "{}")
_set_default_env("ENTITY_JWK", "{}")
_set_default_env("DTO_SCHEMA", "{}")
_set_default_env(
    "DTO_MESSAGE",
    (
        '{"operation":"POST","messageId":"00000000-0000-0000-0000-000000000000",'
        '"body":{"username":"demo","password":"secret"}}'
    ),
)
_set_default_env("LDAP_SERVER", "localhost")
_set_default_env("LDAP_PORT", "389")
_set_default_env("LDAP_USE_SSL", "false")
_set_default_env("LDAP_BASE_DN", "dc=example,dc=com")
_set_default_env("LDAP_BIND_DN", "cn=bind,dc=example,dc=com")
_set_default_env("LDAP_BIND_PASSWORD", "bind-password")
_set_default_env("LDAP_USER_SEARCH_FILTER", "(&(objectClass=person)(uid={username}))")
