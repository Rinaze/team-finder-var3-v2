"""Forms for creating and editing projects."""

from django import forms

from common.validators import validate_github_url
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
        return validate_github_url(
            self.cleaned_data.get("github_url", ""),
            error_message="Укажите ссылку на GitHub-репозиторий.",
        )
