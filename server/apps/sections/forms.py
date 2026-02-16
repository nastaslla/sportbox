from django import forms

from server.apps.sections.models import WeekDay, Section


class SectionForm(forms.ModelForm):
    days = forms.TypedMultipleChoiceField(
        coerce=int,
        choices=WeekDay.choices,
        widget=forms.CheckboxSelectMultiple,
        label="Дни недели",
        required=False,
    )

    class Meta:
        model = Section
        fields = "__all__"
