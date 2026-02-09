from dateutil.relativedelta import relativedelta
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from safedelete import SOFT_DELETE_CASCADE
from safedelete.models import SafeDeleteModel

from allauth.account.signals import user_signed_up
from django.dispatch import receiver
from server.apps.core.models import AbstractPerson, BaseModel

from django.contrib.auth.models import UserManager
from safedelete.managers import SafeDeleteManager
from django.db import models
from typing import ClassVar, Self


class UserManagerWithSafeDelete(SafeDeleteManager, UserManager["User"]):
    pass


class User(AbstractUser, AbstractPerson, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    objects: ClassVar[UserManagerWithSafeDelete] = UserManagerWithSafeDelete()

    first_name = None  # type: ignore
    last_name = None  # type: ignore

    ROLE_CHOICES = [
        ("sportsman", "Спортсмен"),
        ("trainer", "Тренер"),
        ("sponsor", "Меценат"),
        ("manager", "Менеджер"),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default="sportsman",
        verbose_name="Роль пользователя",
        help_text="Выберите роль пользователя в системе",
    )

    coach = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={"role": "trainer"},
        verbose_name="Тренер",
        help_text="Выберите тренера для спортсмена",
        related_name="athletes",
    )

    sport_school = models.CharField(max_length=500, verbose_name="Спортивная школа", blank=True, null=True)

    enrollment_date = models.DateField(verbose_name="Дата зачисления", null=True, blank=True)
    graduation_date = models.DateField(verbose_name="Дата окончания", null=True, blank=True)

    educational_institution = models.CharField(max_length=500, verbose_name="Место учебы", blank=True, null=True)

    class SportType(models.TextChoices):
        NONE = "none", "Не указано"
        GRECO_ROMAN = "greco_roman", "Греко-римская борьба"
        FREESTYLE = "freestyle", "Вольная борьба"
        GRAPPLING = "grappling", "Грэпплинг"
        PANKRATION = "pankration", "Панкратион"

    sport_type = models.CharField(
        max_length=20, choices=SportType.choices, verbose_name="Вид спорта", blank=True, null=True, default=SportType.NONE
    )

    photo = models.ImageField(upload_to="photo/", verbose_name="Фотография", null=True, blank=True)

    start_training_date = models.DateField(verbose_name="Дата начала занятия борьбой", null=True, blank=True)

    address = models.CharField(verbose_name="Адрес проживания", max_length=500, blank=True, null=True)

    class Rank(models.TextChoices):
        NONE = "none", "Нет разряда"
        THIRD_JUNIOR = "third_junior", "Третий юношеский спортивный разряд"
        SECOND_JUNIOR = "second_junior", "Второй юношеский спортивный разряд"
        FIRST_JUNIOR = "first_junior", "Первый юношеский спортивный разряд"
        THIRD = "third", "Третий спортивный разряд"
        SECOND = "second", "Второй спортивный разряд"
        FIRST = "first", "Первый спортивный разряд"
        KMS = "kms", "Кандидат в мастера спорта"
        MS = "ms", "Мастер спорта"
        MSMK = "msmk", "Мастер спорта международного класса"
        ZMS = "zms", "Заслуженный мастер спорта России"

    rank = models.CharField(max_length=20, choices=Rank.choices, verbose_name="Звание/разряд", blank=True, null=True)
    rank_date = models.DateField(verbose_name="Дата получения звания/разряда", blank=True, null=True)
    rank_order_number = models.CharField(
        max_length=100, verbose_name="Номер приказа о получении разряда", blank=True, null=True
    )

    parents: "models.ManyToManyField[Parent, User]" = models.ManyToManyField(
        "Parent", related_name="children", blank=True, verbose_name="Родители"
    )

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"

    def __str__(self: Self) -> str:
        return self.full_name or self.username

    def save(self, *args, **kwargs):
        if self.role != "sportsman":
            self.coach = None

        super().save(*args, **kwargs)

    @property
    def has_benefits(self) -> bool:
        return self.benefits.exists()

    @property
    def is_minor(self):
        if not self.birth_date:
            return False
        today = timezone.now().date()
        age = relativedelta(today, self.birth_date).years
        return age < 18


@receiver(user_signed_up)
def set_trainer_inactive_on_signup(request, user, **kwargs):
    if user.role == "trainer" or user.role == "manager":
        user.is_active = False
        user.save(update_fields=["is_active"])


class Parent(AbstractPerson, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    class Relation(models.TextChoices):
        MOTHER = "mother", "Мать"
        FATHER = "father", "Отец"
        REPRESENTATIVE = "representative", "Представитель"

    email = models.EmailField(verbose_name="Почта", blank=True, null=True)
    relation = models.CharField(
        max_length=20,
        choices=Relation.choices,
        verbose_name="Степень родства",
    )

    class Meta:
        verbose_name = "родитель"
        verbose_name_plural = "родители"

    def __str__(self: Self) -> str:
        return f"{self.full_name} {self.get_relation_display()}"


class Achievement(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    class Status(models.TextChoices):
        ON_MODERATION = "pending", "На модерации"
        APPROVED = "paid", "Одобрено"
        REJECTED = "failed", "Отклонено"

    class Place(models.TextChoices):
        FIRST = "I", "I место"
        SECOND = "II", "II место"
        THIRD = "III", "III место"
        OTHER = "other", "Другое"  # Новый вариант

    name = models.CharField(max_length=500, verbose_name="Название соревнований")
    date = models.DateField(verbose_name="Дата проведения")
    place = models.CharField(max_length=5, choices=Place.choices, verbose_name="Занятое место")
    custom_place = models.PositiveSmallIntegerField(
        verbose_name="Укажите место",
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    user = models.ForeignKey("User", on_delete=models.CASCADE, related_name="achievements", verbose_name="Участник")

    protocol_file = models.FileField(
        upload_to="achievements/protocols/", verbose_name="Файл протокола", null=True, blank=True
    )

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.ON_MODERATION, verbose_name="Статус модерации"
    )

    class Meta:
        verbose_name = "соревнование"
        verbose_name_plural = "соревнования"
        ordering = ["-date"]

    def __str__(self: Self) -> str:
        if self.place == self.Place.OTHER and self.custom_place:
            place_display = f"{self.custom_place} место"
        else:
            place_display = self.get_place_display()
        return f"{self.name} ({self.date}) - {self.user.full_name} - {place_display}"


class Benefit(BaseModel, SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE

    class Status(models.TextChoices):
        ON_MODERATION = "pending", "На модерации"
        APPROVED = "paid", "Одобрено"
        REJECTED = "failed", "Отклонено"



    name = models.CharField(
        max_length=255,
        verbose_name="Название",
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="benefits",
        verbose_name="Пользователь",
    )

    document_file = models.FileField(
        upload_to="benefits/documents/",
        verbose_name="Подтверждающий документ",
        blank=True,
        null=True,
    )

    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.ON_MODERATION, verbose_name="Статус модерации"
    )

    class Meta:
        verbose_name = "льгота"
        verbose_name_plural = "льготы"
        ordering = ["-created_at"]

    def __str__(self: Self) -> str:
        return f"{self.name} — {self.user.full_name}"