"""Requests that carry a NUL character in their path or query string are refused with HTTP 400: PostgreSQL text
cannot hold one, and a list filter given ``%00`` failed with a server error (DAST API scan, 22 November 2026). Request
bodies need no such guard: DRF's text fields already refuse NUL characters."""
from django.http import JsonResponse


class RejectNulCharactersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if "\x00" in request.path or any("\x00" in key or any("\x00" in value for value in values)
                                         for key, values in request.GET.lists()):
            return JsonResponse({"detail": "The request contains a NUL character."}, status=400)
        return self.get_response(request)
