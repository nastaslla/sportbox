from django.shortcuts import redirect
from django.urls import reverse
from django.views import View


class RoleRequiredMixin:
    allowed_roles = ("trainer", "manager")
    redirect_url_name = "profile_view"

    def dispatch(self, request, *args, **kwargs):
        user = request.user

        print(user)

        if user.role not in self.allowed_roles:
            return redirect(reverse(self.redirect_url_name))

        return super().dispatch(request, *args, **kwargs)



