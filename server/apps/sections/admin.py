from django.contrib import admin
from safedelete.admin import SafeDeleteAdmin, highlight_deleted
from server.apps.core.admin import ArchivedOnlyFilter
from server.apps.schedule.admin import ScheduleTimeInline
from server.apps.sections.forms import SectionForm
from server.apps.sections.models import SectionStudent, Section


class SectionStudentInline(admin.TabularInline):
    model = SectionStudent
    extra = 0
    fields = ("student", "created_at", "updated_at")
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("student",)


class SectionStudentUserInline(admin.TabularInline):
    model = SectionStudent
    extra = 0
    fields = ("section", "created_at", "updated_at")
    readonly_fields = ("created_at", "updated_at")
    autocomplete_fields = ("section",)


@admin.register(Section)
class SectionAdmin(SafeDeleteAdmin):
    form = SectionForm
    list_display = (highlight_deleted, "name", "coach")
    list_filter = (ArchivedOnlyFilter,)
    search_fields = ("name",)
    inlines = [SectionStudentInline, ScheduleTimeInline]
    autocomplete_fields = ("coach",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("name",)
