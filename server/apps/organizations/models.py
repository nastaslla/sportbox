from typing import Self

from django.db import models
from safedelete import SOFT_DELETE_CASCADE
from safedelete.models import SafeDeleteModel

from server.apps.core.models import BaseModel


class Organization(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    name = models.CharField(max_length=255, verbose_name="Получатель")
    personal_account = models.CharField(max_length=32, verbose_name="Р/счёт")
    bank_name = models.CharField(max_length=255, verbose_name="Банк получателя")
    correspondent_account = models.CharField(max_length=32, verbose_name="Кор. счёт")
    bik = models.CharField(max_length=9, verbose_name="БИК")
    inn = models.CharField(max_length=12, verbose_name="ИНН получателя")
    kpp = models.CharField(max_length=9, verbose_name="КПП получателя")
    uin = models.CharField(max_length=25, blank=True, null=True, verbose_name="УИН")

    class Meta:
        verbose_name = "организация"
        verbose_name_plural = "организации"
        constraints = [
            models.UniqueConstraint(fields=["inn", "kpp", "personal_account"], name="unique_organization_requisites")
        ]

    def __str__(self: Self) -> str:
        return self.name
