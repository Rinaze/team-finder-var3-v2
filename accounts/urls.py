"""URL patterns for the accounts application."""

from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("list/", views.ParticipantListView.as_view(), name="participants"),
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("edit/", views.profile_edit_view, name="profile-edit"),
    path("password-change/", views.UserPasswordChangeView.as_view(), name="password-change"),
    path("delete/", views.delete_account_view, name="delete-account"),
    path("<int:user_pk>/", views.ProfileDetailView.as_view(), name="profile"),
]
