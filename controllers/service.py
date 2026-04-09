# -*- coding: utf-8 -*-
"""
    This controller handles the service data lifecycle.

"""
import json
import logging.config
from functools import wraps
from inspect import currentframe
from json import JSONDecodeError

from classes import Settings
from constants import STARTING_AT, ENDING_AT, OPERATION_DATA
from constants import operations
from enums import ResponseCodes
from .ldap import validate_ldap_user, LDAPInfrastructureError
from utils import (configure_logging, create_dynamic_dto_model)

_set = Settings()
log = logging.getLogger(__name__)
logging.config.dictConfig(configure_logging())


def service_lifecycle(func):
    """
        This is a function that process messages outside the AMQP controller.
    :return: Response code with the result of this operation
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        """
            This is a Wrapper is used to execute the lifecycle operations.
            With this tool we are going to make templates out of this code.

            TODO: Create the security module to deserialize a JWE message
            TODO: Separate all operation on different methods and use match to execute here

        """
        log.info(STARTING_AT, currentframe().f_code.co_name)
        data = {"response_code": ResponseCodes.AOK.value, "message": "Process OK"}

        def _invalid_payload():
            return {"response_code": ResponseCodes.NOK.value, "message": "Invalid payload"}

        try:
            dto = create_dynamic_dto_model("message", json.loads(_set.dto_message))
            message_payload = args[-1].decode("utf-8") if isinstance(args[-1], bytes) else args[-1]
            message = dto(**json.loads(message_payload))
            log.info(message.body)

            match message.operation:
                case operations.GET:
                    log.info(OPERATION_DATA, message.operation, message.messageId)

                case operations.POST:
                    log.info(OPERATION_DATA, message.operation, message.messageId)
                    body = message.body
                    if isinstance(body, str):
                        try:
                            body = json.loads(body)
                        except JSONDecodeError:
                            data = _invalid_payload()
                            body = None

                    if body is None or not isinstance(body, dict):
                        data = _invalid_payload()
                    else:
                        username = body.get("username")
                        password = body.get("password")
                        if not username or not password:
                            data = _invalid_payload()
                        else:
                            try:
                                is_valid_user = validate_ldap_user(username, password)
                            except LDAPInfrastructureError:
                                log.exception("LDAP infrastructure failure during authentication")
                                data = {
                                    "response_code": ResponseCodes.ERR.value,
                                    "message": "System error"
                                }
                            else:
                                if not is_valid_user:
                                    log.info("LDAP authentication denied for user: %s", username)
                                data = {
                                    "response_code": ResponseCodes.AOK.value if is_valid_user else ResponseCodes.FOR.value,
                                    "message": "Process OK" if is_valid_user else "Process Forbidden"
                                }

                case operations.PUT:
                    log.info(OPERATION_DATA, message.operation, message.messageId)

                case operations.PATCH:
                    log.info(OPERATION_DATA, message.operation, message.messageId)

                case operations.DELETE:
                    log.info(OPERATION_DATA, message.operation, message.messageId)

                case _:
                    pass
        except (JSONDecodeError, UnicodeDecodeError, TypeError, ValueError):
            log.exception("Invalid lifecycle payload")
            data = _invalid_payload()
        except Exception:
            log.exception("Unhandled lifecycle error")
            data = {"response_code": ResponseCodes.ERR.value, "message": "System error"}

        rags = (args[0], args[1], args[2], args[3], data)
        log.info(ENDING_AT, currentframe().f_code.co_name)
        return func(*rags, **kwargs)

    return wrapper
