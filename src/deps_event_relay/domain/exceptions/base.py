__all__ = ["EventRelayException", "NotFoundError", "IllegalArgument"]


class EventRelayException(Exception):
    code = "event_relay_exception"


class BusinessException(EventRelayException):
    code = "business_exception"


class NotFoundError(EventRelayException):
    code = "not_found_error"


class IllegalArgument(EventRelayException):
    code = "illegal_argument"
