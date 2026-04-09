"""
    This class tests controllers/service.py
"""
from unittest.mock import patch
import json

from controllers.service import service_lifecycle
from controllers.ldap import LDAPInfrastructureError
from enums import ResponseCodes


class _FakeDto:
    def __init__(self, **kwargs):
        self.operation = kwargs.get("operation")
        self.messageId = kwargs.get("messageId", "test-message-id")
        self.body = kwargs.get("body")


def _build_message(body):
    return json.dumps({
        "operation": "POST",
        "messageId": "dbc09d10-68ca-11ef-b1cd-afa401cd546c",
        "body": body
    }).encode("utf-8")


def _build_wrapped_target():
    payload = {}

    @service_lifecycle
    def _target(connection, channel, header_frame, delivery_tag, body):
        payload["called"] = True
        payload["body"] = body
        return body

    return _target, payload


def test_service_lifecycle_post_malformed_json_is_handled():
    target, payload = _build_wrapped_target()
    message = _build_message('{"username":"demo","password":"x"')

    with patch("controllers.service.create_dynamic_dto_model", return_value=_FakeDto):
        result = target(None, None, None, 1, message)

    assert payload["called"] is True
    assert result["response_code"] == ResponseCodes.NOK.value
    assert result["message"] == "Invalid payload"


def test_service_lifecycle_post_encoded_string_is_handled():
    target, payload = _build_wrapped_target()
    encoded = "eyJ1c2VybmFtZSI6ICJkZW1vIiwgInBhc3N3b3JkIjogInNlY3JldCJ9"
    message = _build_message(encoded)

    with patch("controllers.service.create_dynamic_dto_model", return_value=_FakeDto):
        result = target(None, None, None, 2, message)

    assert payload["called"] is True
    assert result["response_code"] == ResponseCodes.NOK.value
    assert result["message"] == "Invalid payload"


def test_service_lifecycle_post_missing_fields_is_handled():
    target, payload = _build_wrapped_target()
    missing_password = json.dumps({"username": "demo"})
    message = _build_message(missing_password)

    with patch("controllers.service.create_dynamic_dto_model", return_value=_FakeDto):
        result = target(None, None, None, 3, message)

    assert payload["called"] is True
    assert result["response_code"] == ResponseCodes.NOK.value
    assert result["message"] == "Invalid payload"


def test_service_lifecycle_post_null_body_is_handled():
    target, payload = _build_wrapped_target()
    message = _build_message(None)

    with patch("controllers.service.create_dynamic_dto_model", return_value=_FakeDto):
        result = target(None, None, None, 7, message)

    assert payload["called"] is True
    assert result["response_code"] == ResponseCodes.NOK.value
    assert result["message"] == "Invalid payload"


def test_service_lifecycle_post_valid_credentials_returns_ok():
    target, payload = _build_wrapped_target()
    valid_body = json.dumps({"username": "demo", "password": "secret"})
    message = _build_message(valid_body)

    with patch("controllers.service.create_dynamic_dto_model", return_value=_FakeDto), \
            patch("controllers.service.validate_ldap_user", return_value=True):
        result = target(None, None, None, 4, message)

    assert payload["called"] is True
    assert result["response_code"] == ResponseCodes.AOK.value
    assert result["message"] == "Process OK"


def test_service_lifecycle_post_invalid_credentials_returns_forbidden():
    target, payload = _build_wrapped_target()
    invalid_credentials_body = json.dumps({"username": "demo", "password": "wrong"})
    message = _build_message(invalid_credentials_body)

    with patch("controllers.service.create_dynamic_dto_model", return_value=_FakeDto), \
            patch("controllers.service.validate_ldap_user", return_value=False):
        result = target(None, None, None, 5, message)

    assert payload["called"] is True
    assert result["response_code"] == ResponseCodes.FOR.value
    assert result["message"] == "Process Forbidden"


def test_service_lifecycle_post_ldap_infrastructure_error_returns_system_error():
    target, payload = _build_wrapped_target()
    valid_body = json.dumps({"username": "demo", "password": "secret"})
    message = _build_message(valid_body)

    with patch("controllers.service.create_dynamic_dto_model", return_value=_FakeDto), \
            patch(
                "controllers.service.validate_ldap_user",
                side_effect=LDAPInfrastructureError("ldap down")
            ):
        result = target(None, None, None, 6, message)

    assert payload["called"] is True
    assert result["response_code"] == ResponseCodes.ERR.value
    assert result["message"] == "System error"
