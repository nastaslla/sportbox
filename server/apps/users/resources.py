import string
from typing import Self
import structlog
import re
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.auth.hashers import make_password
import random
from django.utils import timezone

from server import DEFAULT_FROM_EMAIL
from server.apps.users.models import User
from import_export.widgets import CharWidget, DateWidget
from import_export import resources, fields
from django.core.exceptions import ValidationError

logger = structlog.get_logger()


class UserResource(resources.ModelResource):
    full_name = fields.Field(attribute="full_name", column_name="ФИО", widget=CharWidget(), default="")
    email = fields.Field(attribute="email", column_name="Email", widget=CharWidget())
    phone = fields.Field(attribute="phone", column_name="Телефон", widget=CharWidget(), default="")
    username = fields.Field(attribute="username", column_name="Логин", widget=CharWidget(), default="")

    role = fields.Field(attribute="role", column_name="Роль", widget=CharWidget(), default="sportsman")
    sport_school = fields.Field(attribute="sport_school", column_name="Спортивная школа", widget=CharWidget(), default="")
    educational_institution = fields.Field(attribute="educational_institution", column_name="Место учебы", widget=CharWidget(), default="")
    sport_type = fields.Field(attribute="sport_type", column_name="Вид спорта", widget=CharWidget(), default="")
    address = fields.Field(attribute="address", column_name="Адрес проживания", widget=CharWidget(), default="")
    rank = fields.Field(attribute="rank", column_name="Звание/разряд", widget=CharWidget(), default="")
    rank_order_number = fields.Field(attribute="rank_order_number", column_name="Номер приказа о разряде", widget=CharWidget(), default="")

    birth_date = fields.Field(attribute="birth_date", column_name="Дата рождения", widget=DateWidget(format="%d.%m.%Y"), default=None)
    enrollment_date = fields.Field(attribute="enrollment_date", column_name="Дата зачисления", widget=DateWidget(format="%d.%m.%Y"), default=None)
    graduation_date = fields.Field(attribute="graduation_date", column_name="Дата окончания", widget=DateWidget(format="%d.%m.%Y"), default=None)
    start_training_date = fields.Field(attribute="start_training_date", column_name="Дата начала тренировок", widget=DateWidget(format="%d.%m.%Y"),
                                       default=None)
    rank_date = fields.Field(attribute="rank_date", column_name="Дата получения разряда", widget=DateWidget(format="%d.%m.%Y"), default=None)
    created_at = fields.Field(attribute="created_at", column_name="Дата создания")
    updated_at = fields.Field(attribute="updated_at", column_name="Дата обновления")

    class Meta:
        model = User
        import_id_fields = ["email"]
        fields = (
            "username", "full_name", "email", "phone",
            "role", "sport_school", "educational_institution", "sport_type",
            "address", "rank", "rank_order_number", "birth_date",
            "enrollment_date", "graduation_date", "start_training_date", "rank_date", "created_at", "updated_at"
        )
        export_order = (
            "full_name", "email", "phone", "role", "sport_school",
            "educational_institution", "sport_type", "address", "rank",
            "birth_date", "enrollment_date", "graduation_date",
            "start_training_date", "rank_date", "rank_order_number"
        )

    @staticmethod
    def clean_username(email: str) -> str:
        username = email.split("@")[0]
        username = re.sub(r"[^a-zA-Z0-9@.+-_]", "", username)
        return username[:150]

    @staticmethod
    def generate_strong_password() -> str:
        uppercase = string.ascii_uppercase
        lowercase = string.ascii_lowercase
        digits = string.digits

        password = [
            random.choice(uppercase),
            random.choice(lowercase),
            random.choice(digits),
        ]

        all_chars = uppercase + lowercase + digits
        remaining = max(5, 12 - len(password))  # Минимум 8 символов в итоге
        password.extend(random.choice(all_chars) for _ in range(remaining))

        random.shuffle(password)
        return "".join(password)

    @staticmethod
    def send_password_email(username: str, email: str, phone: str, password: str, full_name: str) -> None:
        context = {"username": username, "email": email, "full_name": full_name, "password": password, "phone": phone}

        subject = "Данные вашего аккаунта"

        text_content = render_to_string("emails/imported_user_password.txt", context)
        html_content = render_to_string("emails/imported_user_password.html", context)

        msg = EmailMultiAlternatives(subject, text_content, DEFAULT_FROM_EMAIL, [email])
        msg.attach_alternative(html_content, "text/html")
        msg.send()

    def before_import_row(self, row, **kwargs):
        email = row.get("Email", "")
        if not email:
            raise ValidationError("Email is required for user import")

        password = self.generate_strong_password()
        row["_generated_password"] = password
        row["password"] = password

        row["username"] = self.clean_username(email)

    def import_instance(self, instance, row, **kwargs):
        if '_generated_password' in row:
            instance._generated_password = row['_generated_password']

        return super().import_instance(instance, row, **kwargs)

    def save_instance(self, instance, is_create, row, **kwargs):
        if is_create and hasattr(instance, '_generated_password'):
            instance.password = make_password(instance._generated_password)

        super().save_instance(instance, is_create, row, **kwargs)

    def after_save_instance(self, instance, row, **kwargs):
        super().after_save_instance(instance, row, **kwargs)

        dry_run = kwargs.get('dry_run', False)

        if not dry_run and hasattr(instance, '_generated_password'):
            try:
                self.send_password_email(
                    username=instance.username,
                    email=instance.email,
                    phone=instance.phone or "",
                    password=instance._generated_password,
                    full_name=instance.full_name or "",
                )
            except Exception as e:
                logger.error("password_email_failed", email=instance.email, error=str(e))

            delattr(instance, '_generated_password')

    def validate_instance(self: Self, instance, import_validation_errors=None, **kwargs) -> None:
        super().validate_instance(instance, import_validation_errors, **kwargs)

        if not instance.username:
            instance.username = self.clean_username(instance.email)

        if len(instance.username) > 150:
            raise ValidationError("Логин должен содержать не более 150 символов")

        if not instance.email:
            raise ValidationError("Email обязателен")

        if instance.birth_date and instance.birth_date > timezone.now().date():
            raise ValidationError("Дата рождения не может быть в будущем")

        if instance.enrollment_date and instance.graduation_date:
            if instance.enrollment_date > instance.graduation_date:
                raise ValidationError("Дата зачисления не может быть позже даты окончания")

        if instance.rank_date and instance.rank_date > timezone.now().date():
            raise ValidationError("Дата получения разряда не может быть в будущем")

    @staticmethod
    def dehydrate_full_name(user):
        return user.full_name or ""

    @staticmethod
    def dehydrate_phone(user):
        return user.phone or ""

    @staticmethod
    def dehydrate_role(user):
        role_map = {
            "sportsman": "Спортсмен",
            "trainer": "Тренер",
            "sponsor": "Меценат",
        }
        return role_map.get(user.role, user.role)

    @staticmethod
    def dehydrate_sport_type(user):
        sport_map = {
            "none": "Не указано",
            "greco_roman": "Греко-римская борьба",
            "freestyle": "Вольная борьба",
            "grappling": "Грэпплинг",
            "pankration": "Панкратион",
        }
        return sport_map.get(user.sport_type, user.sport_type)

    @staticmethod
    def dehydrate_rank(user):
        rank_map = {
            "none": "Нет разряда",
            "third_junior": "Третий юношеский спортивный разряд",
            "second_junior": "Второй юношеский спортивный разряд",
            "first_junior": "Первый юношеский спортивный разряд",
            "third": "Третий спортивный разряд",
            "second": "Второй спортивный разряд",
            "first": "Первый спортивный разряд",
            "kms": "Кандидат в мастера спорта",
            "ms": "Мастер спорта",
            "msmk": "Мастер спорта международного класса",
        }
        return rank_map.get(user.rank, user.rank)

    @staticmethod
    def dehydrate_birth_date(user):
        if user.birth_date:
            return user.birth_date.strftime("%d.%m.%Y")
        return ""

    @staticmethod
    def dehydrate_enrollment_date(user):
        if user.enrollment_date:
            return user.enrollment_date.strftime("%d.%m.%Y")
        return ""

    @staticmethod
    def dehydrate_graduation_date(user):
        if user.graduation_date:
            return user.graduation_date.strftime("%d.%m.%Y")
        return ""

    @staticmethod
    def dehydrate_start_training_date(user):
        if user.start_training_date:
            return user.start_training_date.strftime("%d.%m.%Y")
        return ""

    @staticmethod
    def dehydrate_rank_date(user):
        if user.rank_date:
            return user.rank_date.strftime("%d.%m.%Y")
        return ""

    @staticmethod
    def dehydrate_created_at(user):
        if user.created_at:
            local_time = timezone.localtime(user.created_at)
            return local_time.strftime("%d.%m.%Y %H:%M")
        return ""

    @staticmethod
    def dehydrate_updated_at(user):
        if user.updated_at:
            local_time = timezone.localtime(user.updated_at)
            return local_time.strftime("%d.%m.%Y %H:%M")
        return ""

