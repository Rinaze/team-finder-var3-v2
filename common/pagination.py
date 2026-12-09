"""Shared pagination helpers."""

from django.core.paginator import Paginator


def get_page(request, queryset, per_page):
    """Return the requested page for a queryset."""
    return Paginator(queryset, per_page).get_page(request.GET.get("page"))
