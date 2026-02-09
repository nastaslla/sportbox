from typing import Self, cast, TypeVar
from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.views import View
from bs4 import BeautifulSoup
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import UpdateView, FormView, ListView
from django.urls import reverse_lazy

from server.apps.core.views import RoleRequiredMixin
from server.apps.users.forms import ProfileForm, ParentForm, ProfileDetailForm, AchievementForm, UserSearchForm, BenefitForm
from server.apps.users.models import User, Parent, Achievement, Benefit
from django.http import HttpResponse
from django.db import models
from django.http import JsonResponse
from django.http import HttpResponseRedirect

SelfView = TypeVar("SelfView", bound=View)


class ModeratorUserListView(LoginRequiredMixin, RoleRequiredMixin, ListView):
    model = User
    template_name = "page/users/index.html"
    context_object_name = "users"
    paginate_by = 20
    form_class = UserSearchForm

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)

        full_html = render_to_string(
            self.template_name,
            self.get_context_data(),
            request=request
        )

        background_html = self._extract_background_content(full_html)

        request.session['users_background_html'] = background_html
        request.session.modified = True

        return response

    @staticmethod
    def _extract_background_content(full_html):
        try:
            soup = BeautifulSoup(full_html)

            users_block = soup.find('div', class_='page')
            if users_block:
                return str(users_block)
        except ImportError:
            pass
        return full_html

    def get_queryset(self):
        queryset = User.objects.all().order_by('full_name')

        if self.request.user.role == "trainer":
            queryset = queryset.filter(coach=self.request.user)

        form = self.form_class(self.request.GET)

        if form.is_valid():
            return self._apply_filters(queryset, form.cleaned_data)
        return queryset

    @staticmethod
    def _apply_filters(queryset, cleaned_data):
        filter_mapping = {
            'full_name': 'full_name__icontains',
            'phone': 'phone__icontains',
            'email': 'email__icontains',
            'birth_date': 'birth_date',
            'sport_type': 'sport_type',
        }

        filters = {}
        for field, lookup in filter_mapping.items():
            value = cleaned_data.get(field)
            if value and value != 'none':
                filters[lookup] = value

        return queryset.filter(**filters) if filters else queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = self.form_class(self.request.GET)
        context['page_range'] = self._get_page_range(context)
        return context

    @staticmethod
    def _get_page_range(context):
        paginator = context['paginator']
        page_obj = context['page_obj']
        current_page = page_obj.number
        total_pages = paginator.num_pages

        if total_pages <= 5:
            return list(range(1, total_pages + 1))

        ranges = {
            (1, 2): [1, 2, 3, '...', total_pages],
            (total_pages - 1, total_pages): [total_pages - 3, total_pages - 2, total_pages - 1, total_pages],
        }

        for (start, end), page_range in ranges.items():
            if start <= current_page <= end:
                return page_range

        return [current_page - 1, current_page, current_page + 1, '...', total_pages]


class ProfileView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = "page/profile/edit.html"
    success_url = reverse_lazy("profile_view")

    def get_object(self, queryset=None):
        return self.request.user


class UserProfileView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = "page/users/profile/edit.html"

    def get_object(self, queryset=None):
        return get_object_or_404(User, pk=self.kwargs.get('pk'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile_user'] = self.get_object()
        context['users_background_html'] = self.request.session.get('users_background_html', '')
        return context

    def get_success_url(self):
        return reverse_lazy("user_profile_view", kwargs={'pk': self.kwargs.get('pk')})


class MyProfileDetailView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileDetailForm
    template_name = "page/profile/detail.html"
    success_url = reverse_lazy("profile_detail_view")

    def get_object(self, queryset=None):
        return self.request.user


class UserProfileDetailView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileDetailForm
    template_name = "page/users/profile/detail.html"

    def get_object(self, queryset=None):
        return get_object_or_404(User, pk=self.kwargs.get('pk'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile_user'] = self.get_object()
        context['users_background_html'] = self.request.session.get('users_background_html', '')
        return context

    def get_success_url(self):
        return reverse_lazy("user_profile_detail_view", kwargs={'pk': self.kwargs.get('pk')})


class DeletePhotoView(LoginRequiredMixin, View):
    @staticmethod
    def post(request, *args, **kwargs):
        profile = cast(User, request.user)
        if profile.photo:
            profile.photo.delete(save=True)
        return JsonResponse({"status": "ok"})


class AchievementView(LoginRequiredMixin, FormView):
    form_class = AchievementForm
    template_name = "page/profile/achievement/index.html"

    def get_queryset(self):
        return Achievement.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['achievements'] = self.get_queryset()
        return context

    def get_success_url(self):
        return self.request.path

    def form_valid(self, form):
        achievement = form.save(commit=False)
        achievement.user = self.request.user
        achievement.save()
        return super().form_valid(form)


class UserAchievementView(LoginRequiredMixin, FormView):
    form_class = AchievementForm
    template_name = "page/users/profile/achievement/index.html"

    def get_target_user(self):
        return get_object_or_404(User, pk=self.kwargs.get('pk'))

    def get_queryset(self):
        user = self.get_target_user()
        return Achievement.objects.filter(user=user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        target_user = self.get_target_user()
        context['profile_user'] = target_user
        context['achievements'] = self.get_queryset()
        context['users_background_html'] = self.request.session.get('users_background_html', '')
        return context

    def get_success_url(self):
        return self.request.path


class UserAchievementEditView(LoginRequiredMixin, UpdateView):
    model = Achievement
    form_class = AchievementForm
    template_name = "page/users/profile/achievement/edit.html"

    def get_object(self, queryset=None):
        achievement = get_object_or_404(
            Achievement,
            pk=self.kwargs.get('achievement_pk'),
            user__pk=self.kwargs.get('user_pk')
        )
        return achievement

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile_user'] = get_object_or_404(User, pk=self.kwargs.get('user_pk'))
        context['users_background_html'] = self.request.session.get('users_background_html', '')
        return context

    def get_success_url(self):
        return reverse_lazy("user_achievement_list", kwargs={'pk': self.kwargs.get('user_pk')})


class AchievementAddView(LoginRequiredMixin, FormView):
    template_name = "page/profile/achievement/create.html"
    form_class = AchievementForm
    success_url = reverse_lazy("achievement_list")

    def get_queryset(self) -> models.QuerySet[Achievement]:
        return cast(models.QuerySet[Achievement], cast(User, self.request.user).achievements.all())

    def form_valid(self, form: AchievementForm) -> HttpResponse:
        achievement = form.save(commit=False)
        achievement.user = self.request.user
        achievement.save()
        return super().form_valid(form)


class AchievementEditView(LoginRequiredMixin, UpdateView):
    model = Achievement
    form_class = AchievementForm
    template_name = "page/profile/achievement/edit.html"
    success_url = reverse_lazy("achievement_list")

    def get_queryset(self) -> models.QuerySet[Achievement]:
        return cast(models.QuerySet[Achievement], cast(User, self.request.user).achievements.all())


class AchievementDeleteView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        queryset = cast(User, self.request.user).achievements.all()
        achievement = queryset.filter(pk=kwargs["pk"]).first()

        if achievement:
            achievement.delete()

        return HttpResponseRedirect(reverse_lazy("achievement_list"))


class AchievementModerateView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        user = cast(User, request.user)
        queryset = user.achievements.all()
        achievement = queryset.filter(pk=kwargs["pk"]).first()

        if achievement:
            achievement.status = Achievement.Status.ON_MODERATION
            achievement.save()

        return HttpResponseRedirect(reverse_lazy("achievement_list"))


class BenefitView(LoginRequiredMixin, FormView):
    form_class = BenefitForm
    template_name = "page/profile/benefit/index.html"

    def get_queryset(self):
        return Benefit.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['benefits'] = self.get_queryset()
        return context

    def get_success_url(self):
        return self.request.path

    def form_valid(self, form):
        benefit = form.save(commit=False)
        benefit.user = self.request.user
        benefit.save()
        return super().form_valid(form)

class UserBenefitView(LoginRequiredMixin, FormView):
    form_class = BenefitForm
    template_name = "page/users/profile/benefit/index.html"

    def get_target_user(self):
        return get_object_or_404(User, pk=self.kwargs.get('pk'))

    def get_queryset(self):
        user = self.get_target_user()
        return Benefit.objects.filter(user=user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        target_user = self.get_target_user()
        context['profile_user'] = target_user
        context['benefits'] = self.get_queryset()
        context['users_background_html'] = self.request.session.get('users_background_html', '')
        return context

    def get_success_url(self):
        return self.request.path

class UserBenefitEditView(LoginRequiredMixin, UpdateView):
    model = Benefit
    form_class = BenefitForm
    template_name = "page/users/profile/benefit/edit.html"

    def get_object(self, queryset=None):
        achievement = get_object_or_404(
            Benefit,
            pk=self.kwargs.get('benefit_pk'),
            user__pk=self.kwargs.get('user_pk')
        )
        return achievement

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile_user'] = get_object_or_404(User, pk=self.kwargs.get('user_pk'))
        context['users_background_html'] = self.request.session.get('users_background_html', '')
        return context

    def get_success_url(self):
        return reverse_lazy("user_benefit_list", kwargs={'pk': self.kwargs.get('user_pk')})


class BenefitAddView(LoginRequiredMixin, FormView):
    template_name = "page/profile/benefit/create.html"
    form_class = BenefitForm
    success_url = reverse_lazy("benefit_list")

    def get_queryset(self) -> models.QuerySet[Benefit]:
        return cast(models.QuerySet[Benefit], cast(User, self.request.user).benefits.all())

    def form_valid(self, form: BenefitForm) -> HttpResponse:
        benefit = form.save(commit=False)
        benefit.user = self.request.user
        benefit.save()
        return super().form_valid(form)


class BenefitEditView(LoginRequiredMixin, UpdateView):
    model = Benefit
    form_class = BenefitForm
    template_name = "page/profile/benefit/edit.html"
    success_url = reverse_lazy("benefit_list")

    def get_queryset(self) -> models.QuerySet[Benefit]:
        return cast(models.QuerySet[Benefit], cast(User, self.request.user).benefits.all())


class BenefitDeleteView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        queryset = cast(User, self.request.user).benefits.all()
        benefit = queryset.filter(pk=kwargs["pk"]).first()

        if benefit:
            benefit.delete()

        return HttpResponseRedirect(reverse_lazy("benefit_list"))


class BenefitModerateView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        user = cast(User, request.user)
        queryset = user.benefits.all()
        benefit = queryset.filter(pk=kwargs["pk"]).first()

        if benefit:
            benefit.status = Benefit.Status.ON_MODERATION
            benefit.save()

        return HttpResponseRedirect(reverse_lazy("benefit_list"))


class ParentView(LoginRequiredMixin, FormView):
    template_name = "page/profile/parent/index.html"
    form_class = ParentForm

    def get_queryset(self):
        return self.request.user.parents.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['parents'] = self.get_queryset()
        return context

    def get_success_url(self):
        return self.request.path

    def form_valid(self, form):
        parent = form.save()
        self.request.user.parents.add(parent)
        return super().form_valid(form)


class UserParentView(LoginRequiredMixin, FormView):
    template_name = "page/users/profile/parent/index.html"
    form_class = ParentForm

    def get_target_user(self):
        return get_object_or_404(User, pk=self.kwargs.get('pk'))

    def get_queryset(self):
        user = self.get_target_user()
        return user.parents.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        target_user = self.get_target_user()
        context['profile_user'] = target_user
        context['parents'] = self.get_queryset()
        context['users_background_html'] = self.request.session.get('users_background_html', '')
        return context

    def get_success_url(self):
        return self.request.path


class ParentAddView(LoginRequiredMixin, FormView):
    template_name = "page/profile/parent/create.html"
    form_class = ParentForm
    success_url = reverse_lazy("parent_list")

    def get_queryset(self: SelfView) -> models.QuerySet[Parent]:
        return cast(models.QuerySet[Parent], cast(User, self.request.user).parents.all())

    def form_valid(self: Self, form: ParentForm) -> HttpResponse:
        parent, _ = Parent.objects.get_or_create(
            email=form.cleaned_data["email"],
            defaults=form.cleaned_data,
        )
        cast(User, self.request.user).parents.add(parent)
        return super().form_valid(form)


class ParentEditView(LoginRequiredMixin, UpdateView):
    model = Parent
    form_class = ParentForm
    template_name = "page/profile/parent/edit.html"
    success_url = reverse_lazy("parent_list")

    def get_queryset(self: SelfView) -> models.QuerySet[Parent]:
        return cast(models.QuerySet[Parent], cast(User, self.request.user).parents.all())


class ParentDeleteView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        queryset = cast(User, self.request.user).parents.all()
        parent = queryset.filter(pk=kwargs["pk"]).first()

        if parent:
            parent.delete()

        return HttpResponseRedirect(reverse_lazy("parent_list"))
