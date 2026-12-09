"""Views for registration, login, logout, profile, participants and password pages."""

from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import PasswordChangeView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import DetailView, ListView

from common.constants import ITEMS_PER_PAGE
from common.pagination import get_page
from .forms import LoginForm, ProfileEditForm, RegistrationForm
from .models import User


class ParticipantListView(ListView):
    """Page displaying all registered users (12 per page, newest first)."""

    model = User
    template_name = "accounts/participants.html"
    context_object_name = "users"
    paginate_by = ITEMS_PER_PAGE

    def get_queryset(self):
        return User.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_obj"] = get_page(self.request, self.object_list, ITEMS_PER_PAGE)
        return context


class ProfileDetailView(DetailView):
    """Public profile of a participant."""

    model = User
    pk_url_kwarg = "user_pk"
    template_name = "accounts/profile.html"
    context_object_name = "profile_user"
    queryset = User.objects.prefetch_related("projects", "joined_projects")


class UserPasswordChangeView(PasswordChangeView):
    """Password change page for authenticated users."""

    form_class = PasswordChangeForm
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("projects:project-list")

    def form_valid(self, form):
        update_session_auth_hash(self.request, form.user)
        messages.success(self.request, "Пароль успешно изменён.")
        return super().form_valid(form)


def register_view(request):
    """Account creation page; redirects to login after registration."""
    form = RegistrationForm(request.POST or None)
    if not form.is_valid():
        return render(request, "accounts/register.html", {"form": form})
    form.save()
    messages.success(request, "Регистрация прошла успешно. Войдите в свой аккаунт.")
    return redirect("accounts:login")


def login_view(request):
    """Sign-in page based on email and password."""
    form = LoginForm(request.POST or None)
    if not form.is_valid():
        return render(request, "accounts/login.html", {"form": form})
    user = User.objects.filter(
        email__iexact=form.cleaned_data["email"], is_active=True
    ).first()
    if user is None or not user.check_password(form.cleaned_data["password"]):
        form.add_error(None, "Неверный email или пароль.")
        return render(request, "accounts/login.html", {"form": form})
    login(request, user)
    messages.success(request, "Вы вошли в систему.")
    return redirect(request.GET.get("next", reverse_lazy("projects:project-list")))


@login_required
def logout_view(request):
    """Sign out and redirect to the project list."""
    logout(request)
    return redirect("projects:project-list")


@login_required
def profile_edit_view(request):
    """Editing personal data and avatar."""
    form = ProfileEditForm(request.POST or None, request.FILES or None, instance=request.user)
    if not form.is_valid():
        return render(request, "accounts/edit_profile.html", {"form": form})
    form.save()
    messages.success(request, "Профиль обновлён.")
    return redirect("accounts:profile", user_pk=request.user.pk)


@login_required
def delete_account_view(request):
    """Deletion of one's own account."""
    if request.method == "POST":
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, "Аккаунт удалён.")
        return redirect("projects:project-list")
    return render(request, "accounts/delete_account.html")
