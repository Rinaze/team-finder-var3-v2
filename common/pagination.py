"""Shared pagination helpers."""

from django.core.paginator import Paginator

from .constants import ITEMS_PER_PAGE


def get_page(request, queryset, per_page=ITEMS_PER_PAGE):
    """Return the requested page for a queryset."""
    return Paginator(queryset, per_page).get_page(request.GET.get("page"))
