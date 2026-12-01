"""The API's exception handler: DRF's, plus one rule."""
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ValidationError
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    """Django's ValidationError is the client's mistake, not a server error: the ORM raises it when a lookup gets a
    value of the wrong form (a filter on a UUID column given "abc", a date column given "yesterday"), so it is answered
    with HTTP 400 and its messages. The views read their parameters with ``common.params``; this catches any lookup
    that does not."""
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(detail=exc.messages)
    return exception_handler(exc, context)
