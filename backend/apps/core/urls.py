from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("health", views.health, name="health"),
    path("docs", views.api_docs, name="api-docs"),
    path("api/v1/modules", views.modules, name="modules"),
]
