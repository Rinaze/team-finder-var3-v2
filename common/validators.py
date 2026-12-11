"""Shared validation helpers."""

from django import forms
from django.core.exceptions import ValidationError


def validate_github_url(
    url: str,
    error_message: str = "Укажите ссылку на GitHub-профиль или репозиторий.",
) -> str:
    """Validate and normalize a GitHub URL string."""
    cleaned = (url or "").strip()
    if not cleaned:
        return ""
    validated = forms.URLField().clean(cleaned)
    if not validated.lower().startswith(("https://github.com/", "http://github.com/")):
        raise ValidationError(error_message)
    return validated
