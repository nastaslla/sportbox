from typing import Self

from django.contrib import admin
from safedelete.admin import SafeDeleteAdmin, highlight_deleted

from server.apps.core.admin import ArchivedOnlyFilter
from server.apps.schedule.models import ScheduleTime, ScheduleCancellation
from server.apps.sections.models import Section


class ScheduleTimeInline(admin.TabularInline):
    model = ScheduleTime
    extra = 0
    fields = ("start_time", "end_time", "created_at", "updated_at")
    readonly_fields = ("created_at", "updated_at")


@admin.register(ScheduleTime)
class ScheduleTimeAdmin(SafeDeleteAdmin):
    search_fields = ("section__name",)
    list_display = (highlight_deleted, "section", "start_time", "end_time")
    list_filter = (ArchivedOnlyFilter,)

    def has_module_permission(self: Self, _) -> bool:
        return False


@admin.register(ScheduleCancellation)
class ScheduleCancellationAdmin(SafeDeleteAdmin):
    list_display = (highlight_deleted, "section_display", "schedule_time", "date", "coach")
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("schedule_time", "coach")
    list_filter = (ArchivedOnlyFilter,)

    @admin.display(description="Секция")
    def section_display(self: Self, obj: ScheduleTime) -> Section:
        return obj.section
