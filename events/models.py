from django.conf import settings
from django.db import models
from django.utils import timezone


class Timestamped(models.Model):
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Изменено", auto_now=True)

    class Meta:
        abstract = True


class Category(Timestamped):
    name = models.CharField("Название", max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "направление"
        verbose_name_plural = "направления"

    def __str__(self):
        return self.name


class Event(Timestamped):
    category = models.ForeignKey(Category, models.PROTECT, related_name="events",
                                 verbose_name="Направление")
    title = models.CharField("Название", max_length=120)
    description = models.TextField("Описание", max_length=2000)
    date = models.DateField("Дата")
    place = models.CharField("Место встречи", max_length=150)
    volunteers = models.ManyToManyField(settings.AUTH_USER_MODEL, through="Application",
                                       related_name="events", verbose_name="Участники")

    class Meta:
        ordering = ["date", "pk"]
        verbose_name = "мероприятие"
        verbose_name_plural = "мероприятия"

    @property
    def open(self):
        return self.date >= timezone.localdate()

    def __str__(self):
        return self.title


class Application(Timestamped):
    class Status(models.TextChoices):
        NEW = "new", "На рассмотрении"
        APPROVED = "approved", "Одобрена"
        DECLINED = "declined", "Отклонена"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.CASCADE,
                             related_name="applications", verbose_name="Участник")
    event = models.ForeignKey(Event, models.CASCADE, related_name="applications",
                              verbose_name="Мероприятие")
    comment = models.CharField("Комментарий", max_length=300, blank=True)
    status = models.CharField("Статус", max_length=12, choices=Status.choices,
                              default=Status.NEW)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "заявка"
        verbose_name_plural = "заявки"
        constraints = [
            models.UniqueConstraint(fields=["user", "event"], name="one_application")
        ]

    def __str__(self):
        return f"{self.user} — {self.event}"
