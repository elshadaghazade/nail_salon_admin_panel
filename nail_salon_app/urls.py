from django.urls import path
from . import views
from typing import Any

urlpatterns: list[Any] = [
    path("<int:pk>/reports/", views.nailsalon_report, name="nailsalon_report"),
]