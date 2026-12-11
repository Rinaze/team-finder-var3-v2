"""Views for project pages and variant 3 skill management."""

from http import HTTPStatus

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from common.constants import ITEMS_PER_PAGE
from common.pagination import get_page
from .forms import ProjectForm
from .models import Project, Skill


class ProjectListView(ListView):
    """Project feed with skill filtering and pagination."""

    model = Project
    template_name = "projects/project_list.html"
    context_object_name = "projects"
    paginate_by = None

    def get_queryset(self):
        queryset = (
            Project.objects.select_related("author")
            .prefetch_related("skills", "members")
            .annotate(members_count=Count("members", distinct=True))
        )
        self.active_skill = self.request.GET.get("skill", "").strip()
        if self.active_skill:
            queryset = queryset.filter(skills__name__iexact=self.active_skill).distinct()
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "page_obj": get_page(self.request, self.object_list, ITEMS_PER_PAGE),
            "all_skills": Skill.objects.annotate(usage=Count("projects")).filter(usage__gt=0),
            "active_skill": getattr(self, "active_skill", ""),
            "favorite_ids": (
                set(self.request.user.favorites.values_list("id", flat=True))
                if self.request.user.is_authenticated
                else set()
            ),
        })
        return context


class FavoriteProjectsView(LoginRequiredMixin, ListView):
    """Page displaying projects added to favorites by the current user."""

    model = Project
    template_name = "projects/favorites.html"
    context_object_name = "projects"
    paginate_by = None

    def get_queryset(self):
        return (
            self.request.user.favorites.select_related("author")
            .prefetch_related("skills", "members")
            .annotate(members_count=Count("members", distinct=True))
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_obj"] = get_page(self.request, self.object_list, ITEMS_PER_PAGE)
        context["favorite_ids"] = set(self.object_list.values_list("id", flat=True))
        return context


class ProjectDetailView(DetailView):
    """Detailed project page."""

    model = Project
    pk_url_kwarg = "project_pk"
    template_name = "projects/project_detail.html"
    context_object_name = "project"
    queryset = (
        Project.objects.select_related("author").prefetch_related("skills", "members")
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        project = self.object
        context["is_owner"] = (
            self.request.user.is_authenticated and project.author == self.request.user
        )
        context["is_favorite"] = (
            self.request.user.is_authenticated
            and self.request.user.favorites.filter(pk=project.pk).exists()
        )
        return context


class ProjectCreateView(LoginRequiredMixin, CreateView):
    """Publishing a new project."""

    model = Project
    form_class = ProjectForm
    template_name = "projects/project_form.html"

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        self.object.members.add(self.request.user)
        for skill_name in self.request.POST.getlist("skills_list"):
            skill_name = skill_name.strip()
            if skill_name:
                skill, _ = Skill.objects.get_or_create(
                    name__iexact=skill_name,
                    defaults={"name": skill_name},
                )
                self.object.skills.add(skill)
        messages.success(self.request, "Проект опубликован.")
        return response

    def get_success_url(self):
        return reverse("projects:detail", kwargs={"project_pk": self.object.pk})

    def form_invalid(self, form):
        self.extra_context = {
            "draft_skills": [
                s.strip() for s in self.request.POST.getlist("skills_list") if s.strip()
            ]
        }
        return super().form_invalid(form)


class ProjectUpdateView(LoginRequiredMixin, UpdateView):
    """Editing an existing project (owner only)."""

    model = Project
    form_class = ProjectForm
    pk_url_kwarg = "project_pk"
    template_name = "projects/project_form.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            self.object = self.get_object()
            if self.object.author != request.user:
                return HttpResponseForbidden("Редактировать может только автор проекта.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["project"] = self.object
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Изменения сохранены.")
        return response

    def get_success_url(self):
        return reverse("projects:detail", kwargs={"project_pk": self.object.pk})


@login_required
@require_POST
def complete_project_view(request, project_pk):
    """Marking an open project as closed (owner only)."""
    project = get_object_or_404(Project, pk=project_pk)
    if project.author != request.user:
        return HttpResponseForbidden("Завершить проект может только его автор.")
    if project.status == Project.STATUS_CLOSED:
        messages.info(request, "Проект уже завершён.")
        return redirect("projects:detail", project_pk=project_pk)
    project.status = Project.STATUS_CLOSED
    project.save(update_fields=["status", "updated_at"])
    messages.success(request, "Проект помечен как завершённый.")
    return redirect("projects:detail", project_pk=project_pk)


@login_required
@require_POST
def reopen_project_view(request, project_pk):
    """Reopening a closed project (owner only)."""
    project = get_object_or_404(Project, pk=project_pk)
    if project.author != request.user:
        return HttpResponseForbidden("Открыть проект может только его автор.")
    if project.status == Project.STATUS_OPEN:
        messages.info(request, "Проект уже открыт.")
        return redirect("projects:detail", project_pk=project_pk)
    project.status = Project.STATUS_OPEN
    project.save(update_fields=["status", "updated_at"])
    messages.success(request, "Проект снова открыт для набора команды.")
    return redirect("projects:detail", project_pk=project_pk)


@login_required
@require_POST
def join_project_view(request, project_pk):
    """Joining a project (adds the user to members)."""
    project = get_object_or_404(Project, pk=project_pk)
    if project.author == request.user:
        return HttpResponseForbidden("Вы уже являетесь автором этого проекта.")
    if project.status != Project.STATUS_OPEN:
        return HttpResponseForbidden("Набор в проект уже закрыт.")
    if project.members.filter(pk=request.user.pk).exists():
        messages.info(request, "Вы уже участвуете в этом проекте.")
    else:
        project.members.add(request.user)
        messages.success(request, "Вы присоединились к проекту.")
    return redirect("projects:detail", project_pk=project_pk)


@login_required
@require_POST
def leave_project_view(request, project_pk):
    """Leaving a project the user has joined."""
    project = get_object_or_404(Project, pk=project_pk)
    if project.author == request.user:
        return HttpResponseForbidden("Автор не может покинуть собственный проект.")
    project.members.remove(request.user)
    messages.success(request, "Вы покинули проект.")
    return redirect("projects:detail", project_pk=project_pk)


@login_required
@require_POST
def toggle_favorite_view(request, project_pk):
    """Add or remove a project from the user's favorites."""
    project = get_object_or_404(Project, pk=project_pk)
    is_favorite = request.user.favorites.filter(pk=project.pk).exists()
    if is_favorite:
        request.user.favorites.remove(project)
    else:
        request.user.favorites.add(project)
    is_favorite = not is_favorite
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"status": "ok", "is_favorite": is_favorite})
    fallback_url = reverse("projects:detail", kwargs={"project_pk": project_pk})
    next_url = request.POST.get("next", request.META.get("HTTP_REFERER", fallback_url))
    return redirect(next_url)


@login_required
@require_http_methods(["GET", "POST"])
def skills_autocomplete_view(request):
    """Search existing skills for the autocomplete field."""
    query = request.GET.get("term", request.POST.get("term", "")).strip()
    skills = Skill.objects.filter(name__icontains=query)[:10]
    return JsonResponse({"skills": [{"id": skill.pk, "name": skill.name} for skill in skills]})


@login_required
@require_POST
def skill_add_view(request):
    """Attach a skill to a project (owner only)."""
    project = get_object_or_404(Project, pk=request.POST.get("project_id"))
    if project.author != request.user:
        return JsonResponse(
            {"error": "Только автор может управлять навыками проекта."},
            status=HTTPStatus.FORBIDDEN,
        )
    name = request.POST.get("name", "").strip()
    skill_id = request.POST.get("skill_id")
    if skill_id:
        skill = get_object_or_404(Skill, pk=skill_id)
    elif name:
        skill, _ = Skill.objects.get_or_create(name__iexact=name, defaults={"name": name})
    else:
        return JsonResponse({"error": "Укажите навык."}, status=HTTPStatus.BAD_REQUEST)
    project.skills.add(skill)
    return JsonResponse({"id": skill.pk, "name": skill.name, "status": "ok"})


@login_required
@require_POST
def skill_remove_view(request):
    """Detach a skill from a project (owner only)."""
    project = get_object_or_404(Project, pk=request.POST.get("project_id"))
    if project.author != request.user:
        return JsonResponse(
            {"error": "Только автор может управлять навыками проекта."},
            status=HTTPStatus.FORBIDDEN,
        )
    skill = get_object_or_404(Skill, pk=request.POST.get("skill_id"))
    project.skills.remove(skill)
    return JsonResponse({"status": "ok"})
