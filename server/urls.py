from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views import View


class HomeRedirectView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect("profile_view")
        return redirect("account_login")

urlpatterns = [
    path("", HomeRedirectView.as_view(), name="home"),
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
    path("search/", include("server.apps.proxy.urls")),
    path("select2/", include("django_select2.urls")),
    path("", include("server.apps.users.urls")),
    path("", include("server.apps.payments.urls")),
]

if settings.DEBUG and settings.MEDIA_URL.startswith("/media/"):
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
