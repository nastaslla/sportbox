from allauth.account.forms import SignupForm
from django import forms
from server.apps.users.models import Parent, User, Achievement, Benefit


class ProfileForm(forms.ModelForm):
    birth_date = forms.DateField(
        input_formats=[
            "%Y-%m-%d",
        ],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={
                "type": "date",
            },
        ),
        required=False,
    )

    class Meta:
        model = User
        fields = [
            "photo",
            "full_name",
            "email",
            "phone",
            "birth_date",
            "address",
            "educational_institution",
        ]
        widgets = {
            "phone": forms.TextInput(),
        }


class ProfileDetailForm(forms.ModelForm):
    rank_date = forms.DateField(
        input_formats=[
            "%Y-%m-%d",
        ],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={
                "type": "date",
            },
        ),
        required=False,
    )
    rank = forms.ChoiceField(
        choices=User.Rank.choices,
        required=True,
    )
    sport_type = forms.ChoiceField(
        choices=User.SportType.choices,
        required=True,
    )

    class Meta:
        model = User
        fields = [
            "sport_school",
            "sport_type",
            "coach",
            "start_training_date",
            "rank",
            "rank_date",
            "rank_order_number",
        ]


class ParentForm(forms.ModelForm):
    birth_date = forms.DateField(
        input_formats=[
            "%Y-%m-%d",
        ],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={
                "type": "date",
            },
        ),
        required=False,
    )
    relation = forms.ChoiceField(
        choices=Parent.Relation.choices,
        required=True,
    )

    class Meta:
        model = Parent
        fields = ["full_name", "email", "phone", "birth_date", "relation"]
        widgets = {
            "phone": forms.TextInput(attrs={"placeholder": "Номер телефона"}),
        }


class BenefitForm(forms.ModelForm):
    document_file = forms.FileField(required=False, widget=forms.FileInput(attrs={"class": "page-form__input"}))
    status = forms.ChoiceField(
        choices=Benefit.Status.choices,
        required=False,
    )
    class Meta:
        model = Benefit
        fields = ["name", "document_file", "status"]


class AchievementForm(forms.ModelForm):
    date = forms.DateField(
        input_formats=[
            "%Y-%m-%d",
        ],
        widget=forms.DateInput(
            format="%Y-%m-%d",
            attrs={
                "type": "date",
            },
        ),
        required=False,
    )
    place = forms.ChoiceField(
        choices=Achievement.Place.choices,
        required=False,
    )
    protocol_file = forms.FileField(required=False, widget=forms.FileInput(attrs={"class": "page-form__input"}))

    custom_place = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=100,
    )

    status = forms.ChoiceField(
        choices=Achievement.Status.choices,
        required=False,
    )

    class Meta:
        model = Achievement
        fields = ["name", "date", "place", "custom_place", "protocol_file", "status"]


class CustomSignupForm(SignupForm):
    role = forms.ChoiceField(
        choices=User.ROLE_CHOICES,
        label="Роль",
        required=True,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].initial = "sportsman"

    def save(self, request):
        user = super().save(request)
        user.role = self.cleaned_data["role"]
        user.save()
        return user


class UserSearchForm(forms.Form):
    full_name = forms.CharField(required=False)
    phone = forms.CharField(required=False)
    email = forms.CharField(required=False)
    birth_date = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    sport_type = forms.ChoiceField(required=False, choices=User.SportType.choices)
