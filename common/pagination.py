"""The API's page-number pagination: 20 items a page by default; ?page_size= up to 100 (the OpenAPI file documents it)."""
from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
