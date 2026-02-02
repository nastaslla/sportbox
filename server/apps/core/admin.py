from typing import Iterable, Self
from django.contrib import admin
from django.contrib.admin import SimpleListFilter
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Group
from django.contrib.sites.models import Site
from django.db.models import Model, QuerySet

from allauth.account.models import EmailAddress
from allauth.socialaccount.models import SocialAccount, SocialApp, SocialToken
from sequences.models import Sequence


admin.site.unregister(Group)
admin.site.unregister(EmailAddress)
admin.site.unregister(SocialAccount)
admin.site.unregister(SocialApp)
admin.site.unregister(SocialToken)
admin.site.unregister(Site)
admin.site.unregister(Sequence)

admin.site.site_header = "Администрирование"
admin.site.site_title = "Админ панель"
admin.site.index_title = "Добро пожаловать"


class ArchivedOnlyFilter(SimpleListFilter):
    title = "архив"
    parameter_name = "archived"

    def lookups(self: Self, _, __) -> Iterable[tuple[str, str]]:
        return (
            ("yes", "Только архивированные"),
        )

    def queryset(self: Self, _, queryset: QuerySet[Model]) -> QuerySet[Model] | None:
        if self.value() is None:
            return queryset.filter(deleted__isnull=True)
        if self.value() == "yes":
            return queryset.filter(deleted__isnull=False)
        if self.value() == "no":
            return queryset.filter(deleted__isnull=True)
        return queryset


@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    def has_module_permission(self: Self, _) -> bool:
        return False


@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    list_display = ("user", "content_type", "action_time", "action_flag")
    list_filter = ("action_time", "user", "content_type", "action_flag")
    search_fields = ("object_repr", "change_message")
    date_hierarchy = "action_time"

    readonly_fields = (
        "user",
        "content_type",
        "object_id",
        "object_repr",
        "action_flag",
        "action_time",
        "change_message",
    )

    def has_add_permission(self: Self, _) -> bool:
        return False

    def has_change_permission(self: Self, _, __: LogEntry | None = None) -> bool:
        return False
