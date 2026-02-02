import uuid
from django.utils import timezone
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(default=timezone.now, verbose_name="Создан")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлён")

    class Meta:
        abstract = True


class AbstractPerson(BaseModel):
    full_name = models.CharField(max_length=300, verbose_name="ФИО", blank=True, null=True)
    phone = PhoneNumberField(blank=True, null=True, verbose_name="Телефон")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Дата рождения")

    class Meta:
        abstract = True
