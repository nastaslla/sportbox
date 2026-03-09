from typing import Self

from django.db import models
from safedelete import SOFT_DELETE_CASCADE
from safedelete.models import SafeDeleteModel
from simple_history.models import HistoricalRecords

from server.apps.core.models import BaseModel
from server.apps.organizations.models import Organization
from server.apps.sections.models import Section
from server.apps.users.models import User


class PaymentEvent(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Сумма в рублях")
    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="payment_events", verbose_name="Организация"
    )

    description = models.TextField(verbose_name="Описание")
    users = models.ManyToManyField(
        User,
        blank=True,
        related_name="users_payment_events",
        verbose_name="Видно пользователям",
    )

    class MandatoryType(models.TextChoices):
        NONE = "none", "Не указано"
        ATHLETE = "athlete", "Спортсмен"
        COACH = "coach", "Тренер"
        BOTH = "both", "Спортсмен и тренер"
        SPONSOR = "sponsor", "Меценат"

    mandatory_for = models.CharField(
        max_length=20,
        choices=MandatoryType.choices,
        default="none",
        verbose_name="Обязательно для",
        null=True,
        blank=True,
    )

    sections = models.ManyToManyField(
        Section,
        blank=True,
        related_name="payment_events",
        verbose_name="Секции",
        help_text="Если выбраны, платеж будет виден только ученикам этих секций",
    )

    class Meta:
        verbose_name = "пожертвование"
        verbose_name_plural = "пожертвования"

    def __str__(self: Self) -> str:
        return f"Сбор для {self.organization.name} {self.description}"


class Payment(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE
    history = HistoricalRecords()

    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name="payments", verbose_name="Пользователь", blank=True, null=True)
    users = models.ManyToManyField(
        User,
        related_name="group_payments",
        verbose_name="Участники платежа",
        blank=True,
    )
    payer_name = models.CharField(
        max_length=255,
        verbose_name="Имя плательщика",
        blank=True,
        null=True,
    )
    session_key = models.CharField(max_length=40, null=True, blank=True, db_index=True)
    payment_event = models.ForeignKey(
        PaymentEvent, on_delete=models.PROTECT, related_name="payments", verbose_name="Событие"
    )
    payment_number = models.PositiveIntegerField(unique=True, verbose_name="Номер платежа", blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Сумма платежа")

    class Status(models.TextChoices):
        NONE = "none", "Не указано"
        PENDING = "pending", "Ожидание"
        PAID = "paid", "Оплачен"
        FAILED = "failed", "Ошибка"

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default="pending",
        verbose_name="Статус",
    )
    purpose = models.CharField(max_length=255, verbose_name="Назначение платежа")
    qr_code_data = models.TextField(blank=True, null=True, verbose_name="QR код")

    class Meta:
        verbose_name = "платёж"
        verbose_name_plural = "платежи"

    def __str__(self: Self) -> str:
        return f"{self.purpose}"

    def save(self, *args, **kwargs):
        if not self.payer_name and self.user:
            self.payer_name = self.user.get_full_name() or self.user.username

        if self.payment_event and self.amount and self.purpose:
            self.qr_code_data = self._generate_qr_code_data()

        super().save(*args, **kwargs)

    def _generate_qr_code_data(self) -> str:
        org = self.payment_event.organization
        required_fields = [
            "ST00012",
            f"Purpose={self.purpose}",
            f"Sum={int(self.amount * 100)}",
            f"Name={org.name}",
            f"PersonalAcc={org.personal_account}",
            f"BankName={org.bank_name}",
            f"CorrespAcc={org.correspondent_account}",
            f"BIC={org.bik}",
            f"PayeeINN={org.inn}",
            f"KPP={org.kpp}",
        ]
        optional_fields = [f"UIN={org.uin}" if org.uin else None]
        return "|".join(required_fields + [f for f in optional_fields if f])

    @property
    def is_overpaid(self) -> bool:
        if not self.payment_event or self.amount is None:
            return False
        return self.amount > self.payment_event.amount
