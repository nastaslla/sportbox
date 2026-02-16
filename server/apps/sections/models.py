from typing import Self

from django.db import models
from safedelete.models import SafeDeleteModel, SOFT_DELETE_CASCADE

from server.apps.core.models import BaseModel
from server.apps.users.models import User


class WeekDay(models.IntegerChoices):
    MON = 1, "Понедельник"
    TUE = 2, "Вторник"
    WED = 3, "Среда"
    THU = 4, "Четверг"
    FRI = 5, "Пятница"
    SAT = 6, "Суббота"
    SUN = 7, "Воскресенье"


class Section(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    name = models.CharField(max_length=255, verbose_name="Название секции")
    description = models.TextField(blank=True, verbose_name="Описание")
    coach = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="coached_sections",
        verbose_name="Тренер",
        limit_choices_to={"role": "trainer"},
    )

    days = models.JSONField(default=list, blank=True, verbose_name="Дни недели")

    class Meta:
        verbose_name = "Секция"
        verbose_name_plural = "Секции"

    def __str__(self: Self) -> str:
        return self.name


class SectionStudent(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name="students", verbose_name="Секция")
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollments", verbose_name="Ученик")

    class Meta:
        verbose_name = "участие в секции"
        verbose_name_plural = "участие в секциях"
        unique_together = ("section", "student")

    def __str__(self: Self) -> str:
        return f"{self.section} - {self.student}"

    def has_student(self, user):
        return self.students.filter(student=user).exists()
