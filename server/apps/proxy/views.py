import json

import httpx
from typing import Any, Self
from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.views import View


class DaDataAddressProxyView(LoginRequiredMixin, View):
    async def post(self: Self, request: HttpRequest, *args: Any, **kwargs: Any) -> JsonResponse:
        try:
            body: dict[str, Any] = json.loads(request.body.decode("utf-8"))
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://suggestions.dadata.ru/suggestions/api/4_1/rs/suggest/address",
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Authorization": f"Token {settings.DADATA_TOKEN}",
                },
                json=body,  # передаем корректный словарь
            )

        return JsonResponse(resp.json(), safe=False, status=resp.status_code)


class VkCitiesProxyView(LoginRequiredMixin, View):
    async def get(self: Self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        params = {
            "q": request.GET.get("q", ""),
            "access_token": settings.VK_TOKEN,
            "v": request.GET.get("v", ""),
        }
        async with httpx.AsyncClient() as client:
            resp = await client.get("https://api.vk.com/method/database.getCities", params=params)
        return JsonResponse(resp.json(), safe=False, status=resp.status_code)


class VkSchoolsProxyView(LoginRequiredMixin, View):
    async def get(self: Self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        params = {
            "q": request.GET.get("q", ""),
            "city_id": request.GET.get("city_id", ""),
            "access_token": settings.VK_TOKEN,
            "v": request.GET.get("v", ""),
        }
        async with httpx.AsyncClient() as client:
            resp = await client.get("https://api.vk.com/method/database.getSchools", params=params)
        return JsonResponse(resp.json(), safe=False, status=resp.status_code)
