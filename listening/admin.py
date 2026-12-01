from django.contrib import admin

from .models import AuthorSuppression


@admin.register(AuthorSuppression)
class AuthorSuppressionAdmin(admin.ModelAdmin):
    list_display = ("platform", "handle", "reason", "created_at")
    list_filter = ("platform",)
    search_fields = ("handle", "reason")
