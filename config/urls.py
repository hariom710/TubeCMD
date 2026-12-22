"""config URL Configuration."""
from django.urls import path

from generator import views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/options/", views.api_options, name="api_options"),
    path("api/generate/", views.api_generate, name="api_generate"),
    path("health/", views.health, name="health"),
]
