from django import forms
from django_select2.forms import ModelSelect2TagWidget

from server.apps.payments.models import PaymentEvent, Payment
from server.apps.sections.models import Section
from server.apps.users.models import User


class BankStatementUploadForm(forms.Form):
    statement_file = forms.FileField(label="Файл выписки")


class PublicPaymentForm(forms.Form):
    amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=1,
        required=True,
    )
    payer_name = forms.CharField(
        max_length=255,
        required=False,
    )


class PaymentEventSearchForm(forms.Form):
    description = forms.CharField(required=False)
    mandatory_for = forms.ChoiceField(required=False, choices=PaymentEvent.MandatoryType.choices)
    amount = forms.CharField(required=False)


class PaymentSearchForm(forms.Form):
    full_name = forms.CharField(required=False)
    purpose = forms.CharField(required=False)
    amount = forms.CharField(required=False)
    status = forms.ChoiceField(required=False, choices=Payment.Status.choices)


class PaymentEventForm(forms.ModelForm):
    users = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        required=False,
        widget=ModelSelect2TagWidget(
            model=User,
            search_fields=['full_name__icontains'],
            attrs={
                "data-minimum-input-length": 0,
                "data-placeholder": "Выбрать",
                "data-close-on-select": "false",
            }
        )
    )

    sections = forms.ModelMultipleChoiceField(
        queryset=Section.objects.all(),
        required=False,
        widget=ModelSelect2TagWidget(
            model=Section,
            search_fields=['name__icontains'],
            attrs={
                "data-minimum-input-length": 0,
                "data-placeholder": "Выбрать",
                "data-close-on-select": "false",
            }
        )
    )

    mandatory_for = forms.ChoiceField(
        choices=PaymentEvent.MandatoryType.choices,
        required=True,
    )

    class Meta:
        model = PaymentEvent
        fields = ["organization", "description", "amount", "mandatory_for", "sections", "users"]


class PaymentForm(forms.ModelForm):
    users = forms.ModelMultipleChoiceField(
        queryset=User.objects.all(),
        required=False,
        widget=ModelSelect2TagWidget(
            model=User,
            search_fields=['full_name__icontains'],
            attrs={
                "data-minimum-input-length": 0,
                "data-placeholder": "Выбрать",
                "data-close-on-select": "false",
            }
        )
    )


    status = forms.ChoiceField(
        choices=Payment.Status.choices,
        required=True,
    )

    class Meta:
        model = Payment
        fields = ["users", "payer_name", "amount", "status"]
