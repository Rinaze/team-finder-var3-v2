"""Forms for creating and editing projects."""

from django import forms
from django.core.exceptions import ValidationError

from .models import Project


class ProjectForm(forms.ModelForm):
    """Creation and editing form for a project."""

    class Meta:
        model = Project
        fields = ("title", "description", "github_url", "status")
        widgets = {
            "github_url": forms.URLInput(
                attrs={"placeholder": "https://github.com/username/repository"}
            ),
        }

    def clean_github_url(self):
        url = self.cleaned_data.get("github_url", "").strip()
        if url and not url.lower().startswith((
            "https://github.com/", "http://github.com/"
        )):
            raise ValidationError("Укажите ссылку на GitHub-репозиторий.")
        return url
