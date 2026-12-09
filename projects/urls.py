"""URL patterns for the projects application."""

from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("", views.ProjectListView.as_view(), name="project-list"),
    path("list/", views.ProjectListView.as_view(), name="project-list-page"),
    path("favorites/", views.FavoriteProjectsView.as_view(), name="favorites"),
    path("create/", views.ProjectCreateView.as_view(), name="project-create"),
    path("<int:project_pk>/", views.ProjectDetailView.as_view(), name="detail"),
    path("<int:project_pk>/edit/", views.ProjectUpdateView.as_view(), name="project-edit"),
    path("<int:project_pk>/complete/", views.complete_project_view, name="complete"),
    path("<int:project_pk>/reopen/", views.reopen_project_view, name="reopen"),
    path("<int:project_pk>/join/", views.join_project_view, name="join"),
    path("<int:project_pk>/leave/", views.leave_project_view, name="leave"),
    path("<int:project_pk>/favorite/", views.toggle_favorite_view, name="toggle-favorite"),
    path("api/skills/", views.skills_autocomplete_view, name="skills-autocomplete"),
    path("api/skills/add/", views.skill_add_view, name="skill-add"),
    path("api/skills/remove/", views.skill_remove_view, name="skill-remove"),
]
