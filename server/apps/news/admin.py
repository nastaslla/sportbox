from typing import Self

from django.contrib import admin
from safedelete.admin import SafeDeleteAdmin, highlight_deleted

from server.apps.core.admin import ArchivedOnlyFilter
from server.apps.news.models import News, NewsCategory


@admin.register(News)
class NewsAdmin(SafeDeleteAdmin):
    list_display = (highlight_deleted, "title", "is_published", "published_at")
    list_filter = (ArchivedOnlyFilter, "is_published", "published_at", "categories")
    search_fields = ("title", "description")
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("author", "categories")


@admin.register(NewsCategory)
class NewsCategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)

    def has_module_permission(self: Self, _) -> bool:
        return False
