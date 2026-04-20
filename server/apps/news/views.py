from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView


class NewsView(LoginRequiredMixin, TemplateView):
    template_name = "page/news/index.html"
