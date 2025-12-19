from django.urls import path
from .views import fetch_earthquake

urlpatterns = [
    path("fetch/", fetch_earthquake),
]