from django.urls import path

from server.apps.proxy.views import DaDataAddressProxyView, VkSchoolsProxyView, VkCitiesProxyView

urlpatterns = [
    path("address/", DaDataAddressProxyView.as_view(), name="search_address"),
    path("cities/", VkCitiesProxyView.as_view(), name="search_cities"),
    path("schools/", VkSchoolsProxyView.as_view(), name="search_schools"),
]
