from typing import Self

from django.db import models
from django.core.exceptions import ValidationError
from safedelete.models import SafeDeleteModel, SOFT_DELETE_CASCADE

from server.apps.core.models import BaseModel
from server.apps.sections.models import Section
from server.apps.users.models import User


class ScheduleTime(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="schedule_times", verbose_name="Секция")
    start_time = models.TimeField(verbose_name="Начало")
    end_time = models.TimeField(verbose_name="Окончание")

    def clean(self):
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError("Время начала должно быть раньше окончания")

    class Meta:
        verbose_name = "время занятия"
        verbose_name_plural = "время занятий"

    def __str__(self: Self) -> str:
        return f"{self.section.name} | {self.start_time.strftime('%H:%M')}–{self.end_time.strftime('%H:%M')}"


class ScheduleCancellation(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    schedule_time = models.ForeignKey(
        ScheduleTime, on_delete=models.CASCADE, related_name="cancellations", verbose_name="Время занятия"
    )
    coach = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="cancellations", verbose_name="Тренер"
    )
    date = models.DateField(verbose_name="Дата отмены")
    reason = models.TextField(blank=True, null=True, verbose_name="Причина отмены")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["schedule_time", "date"], name="unique_schedule_time_date")]
        verbose_name = "отменить занятия"
        verbose_name_plural = "отменить занятия"

    def __str__(self: Self) -> str:
        return f"{self.schedule_time} на {self.date}"
