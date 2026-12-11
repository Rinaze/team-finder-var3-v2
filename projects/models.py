"""Models for the projects application (variant 3: project skills)."""

from django.conf import settings
from django.db import models

from common.constants import PROJECT_TITLE_MAX_LENGTH, SKILL_NAME_MAX_LENGTH


class Skill(models.Model):
    """A technology or competency tag attached to a project."""

    name = models.CharField(
        "Название навыка", max_length=SKILL_NAME_MAX_LENGTH, unique=True
    )

    class Meta:
        verbose_name = "навык"
        verbose_name_plural = "навыки"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Project(models.Model):
    """A pet project published on the TeamFinder platform."""

    STATUS_OPEN = "open"
    STATUS_CLOSED = "closed"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Открыт набор"),
        (STATUS_CLOSED, "Проект завершён"),
    ]

    title = models.CharField("Название проекта", max_length=PROJECT_TITLE_MAX_LENGTH)
    description = models.TextField("Описание проекта", blank=True)
    github_url = models.URLField("Ссылка на GitHub репозиторий", blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="projects",
        verbose_name="Автор",
    )
    status = models.CharField(
        "Статус",
        max_length=max(len(status_code) for status_code, _ in STATUS_CHOICES),
        choices=STATUS_CHOICES,
        default=STATUS_OPEN,
    )
    skills = models.ManyToManyField(
        Skill,
        related_name="projects",
        blank=True,
        verbose_name="Необходимые навыки",
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="joined_projects",
        blank=True,
        verbose_name="Участники",
    )
    created_at = models.DateTimeField("Дата публикации", auto_now_add=True)
    updated_at = models.DateTimeField("Дата обновления", auto_now=True)

    class Meta:
        verbose_name = "проект"
        verbose_name_plural = "проекты"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
