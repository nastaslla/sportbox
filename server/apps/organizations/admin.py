from django.contrib import admin
from safedelete.admin import SafeDeleteAdmin, highlight_deleted
from server.apps.core.admin import ArchivedOnlyFilter
from server.apps.organizations.models import Organization


@admin.register(Organization)
class OrganizationAdmin(SafeDeleteAdmin):
    list_display = (highlight_deleted, "inn", "kpp", "personal_account", "bank_name", "bik")
    list_filter = (ArchivedOnlyFilter,)
    search_fields = ("name", "inn", "kpp", "personal_account", "bank_name", "bik")
    readonly_fields = ("created_at", "updated_at")
