from typing import Self, Any

from django.db import models
from django.utils import timezone
from safedelete.models import SafeDeleteModel, SOFT_DELETE_CASCADE
from django.core.validators import MaxLengthValidator

from server.apps.core.models import BaseModel
from server.apps.users.models import User


class NewsCategory(BaseModel):
    name = models.CharField(max_length=100, unique=True, verbose_name="Категория")

    class Meta:
        verbose_name = "категория новости"
        verbose_name_plural = "категории новостей"

    def __str__(self: Self) -> str:
        return self.name


class News(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    title = models.CharField(max_length=255, verbose_name="Заголовок")
    description = models.TextField(
        verbose_name="Описание",
        validators=[
            MaxLengthValidator(10000),
        ],
    )
    is_published = models.BooleanField(default=False, verbose_name="Опубликовано")
    published_at = models.DateTimeField(blank=True, null=True, verbose_name="Дата публикации")
    author = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Автор")
    categories = models.ManyToManyField(NewsCategory, related_name="news", blank=True, verbose_name="Категории")

    class Meta:
        verbose_name = "новость"
        verbose_name_plural = "новости"
        ordering = ("-published_at",)

    def __str__(self: Self) -> str:
        return self.title

    def save(self, *args: Any, **kwargs: Any) -> None:
        if self.is_published and not self.published_at:
            self.published_at = timezone.now()
        elif not self.is_published:
            self.published_at = None

        super().save(*args, **kwargs)
