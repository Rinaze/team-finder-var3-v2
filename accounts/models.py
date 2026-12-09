"""Custom user model and manager for the accounts application."""

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.core.validators import RegexValidator
from django.db import models

from common.constants import NAME_MAX_LENGTH, PHONE_MAX_LENGTH, GITHUB_URL_MAX_LENGTH

phone_validator = RegexValidator(
    r"^\\+?\\d[\\d\\s\\-()]{9,19}$",
    "Введите корректный номер телефона.",
)


class UserManager(BaseUserManager):
    """Manager implementing email-based authentication."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError("Поле email обязательно для заполнения.")
        email = self.normalize_email(email).lower()
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Суперпользователь должен иметь is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Суперпользователь должен иметь is_superuser=True.")
        return self._create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Registered participant of the TeamFinder platform."""

    email = models.EmailField("email", unique=True)
    first_name = models.CharField("Имя", max_length=NAME_MAX_LENGTH)
    last_name = models.CharField("Фамилия", max_length=NAME_MAX_LENGTH)
    middle_name = models.CharField("Отчество", max_length=NAME_MAX_LENGTH, blank=True)
    phone = models.CharField(
        "Телефон", max_length=PHONE_MAX_LENGTH, blank=True, validators=[phone_validator]
    )
    github_url = models.URLField("Ссылка на GitHub", max_length=GITHUB_URL_MAX_LENGTH, blank=True)
    avatar = models.ImageField("Аватар", upload_to="avatars/", blank=True, null=True)
    bio = models.TextField("О себе", blank=True)
    favorites = models.ManyToManyField(
        "projects.Project", related_name="favorited_by", blank=True,
        verbose_name="Избранные проекты",
    )
    is_active = models.BooleanField(
        "активен", default=True,
        help_text="Определяет, может ли пользователь входить в систему.",
    )
    is_staff = models.BooleanField(
        "персонал", default=False,
        help_text="Определяет доступ к панели администратора.",
    )
    date_joined = models.DateTimeField("дата регистрации", auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        verbose_name = "пользователь"
        verbose_name_plural = "пользователи"
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.email})"

    def get_full_name(self):
        return " ".join(
            part for part in (self.last_name, self.first_name, self.middle_name) if part
        )
