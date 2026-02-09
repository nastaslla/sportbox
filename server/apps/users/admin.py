from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django import forms
from django.utils.html import format_html
from import_export.admin import ImportExportModelAdmin
from rangefilter.filters import DateRangeFilter
from safedelete.admin import SafeDeleteAdmin, highlight_deleted
from server.apps.core.admin import ArchivedOnlyFilter
from server.apps.sections.admin import SectionStudentUserInline
from server.apps.users.models import User, Parent, Achievement, Benefit
from server.apps.users.resources import UserResource


class ParentUserInline(admin.TabularInline):
    model = User.parents.through
    extra = 0
    verbose_name = "Ребёнок"
    verbose_name_plural = "Дети"
    autocomplete_fields = ("user",)


class UserAdminForm(forms.ModelForm):
    class Meta:
        model = User
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.photo:
            self.fields["photo"].help_text = format_html(
                '<img src="{}" width="150" height="150" '
                'style="object-fit: cover; border-radius: 8px; margin: 10px 0;" />',
                self.instance.photo.url,
            )


class MyStudentsFilter(admin.SimpleListFilter):
    title = "Мои ученики"
    parameter_name = 'my_students'

    def lookups(self, request, model_admin):
        return [
            ('yes', 'Да'),
        ]

    def queryset(self, request, queryset):
        if self.value() == 'yes' and hasattr(request.user, 'coach'):
            return queryset.filter(coach=request.user)
        return queryset




@admin.register(User)
class CustomUserAdmin(ImportExportModelAdmin, UserAdmin, SafeDeleteAdmin):
    form = UserAdminForm
    resource_class = UserResource
    list_display = (highlight_deleted, "username", "email", "full_name", "birth_date", "phone", "sport_type", "benefits_list")
    list_filter = (
        ArchivedOnlyFilter,
        ('birth_date', DateRangeFilter),
        MyStudentsFilter,
        "role",
        "sport_type",
    )
    search_fields = ("username", "full_name", "email", "phone")
    filter_horizontal = ("parents",)
    autocomplete_fields = ("parents",)
    inlines = [SectionStudentUserInline]

    fieldsets = (
        (
            "Личная информация",
            {
                "fields": (
                    "username",
                    "photo",
                    "full_name",
                    "role",
                    "email",
                    "phone",
                    "birth_date",
                    "address",
                    "sport_type",
                    "sport_school",
                    "enrollment_date",
                    "graduation_date",
                    "educational_institution",
                    "start_training_date",
                    "rank",
                    "rank_date",
                    "rank_order_number",
                    "parents",
                    "coach",
                    "created_at",
                    "updated_at",
                )
            },
        ),
        (
            "Права доступа",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                )
            },
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "password1",
                    "password2",
                    "full_name",
                    "email",
                    "phone",
                    "birth_date",
                    "parents",
                    "sport_type",
                    "role",
                    "sport_school",
                    "enrollment_date",
                    "graduation_date",
                    "educational_institution",
                    "start_training_date",
                    "rank",
                    "rank_date",
                    "rank_order_number",
                    "photo",
                    "address",
                    "is_active",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
    )

    @admin.display(description="Льготы")
    def benefits_list(self, obj: User):
        benefits = obj.benefits.all()
        if not benefits.exists():
            return "—"
        return ", ".join(b.name for b in benefits)

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))
        if obj:
            readonly_fields.append("photo_preview")
        return readonly_fields

    readonly_fields = ("created_at", "updated_at")
    search_help_text = "Поиск по имени, фамилии, телефону, email, username"


@admin.register(Parent)
class ParentAdmin(SafeDeleteAdmin):
    list_display = (
        highlight_deleted,
        "full_name",
        "birth_date",
        "phone",
        "email",
        "relation",
    )
    list_filter = (ArchivedOnlyFilter, "relation")
    search_fields = ("full_name", "phone", "email")
    readonly_fields = ("created_at", "updated_at")
    inlines = [ParentUserInline]


@admin.register(Achievement)
class AchievementAdmin(SafeDeleteAdmin):
    list_display = (
        highlight_deleted,
        "name",
        "date",
        "place",
        "user",
        "status",
        "protocol_file",
    )
    autocomplete_fields = ("user",)
    readonly_fields = ("created_at", "updated_at", "protocol_file")
    list_filter = (ArchivedOnlyFilter, "user")

@admin.register(Benefit)
class BenefitAdmin(SafeDeleteAdmin):
    list_display = (
        highlight_deleted,
        "name",
        "user",
        "document_file",
        "status",
        "created_at",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "document_file",
    )

    list_filter = (
        ArchivedOnlyFilter,
        "user",
    )
    autocomplete_fields = ("user",)
