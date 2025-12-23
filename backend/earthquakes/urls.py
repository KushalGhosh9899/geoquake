from django.urls import path
from .views import fetch_earthquake, list_earthquakes, nearby_earthquakes, earthquake_stats

urlpatterns = [
    path("fetch/", fetch_earthquake, name='fetch-earthquakes'),
    path('', list_earthquakes, name='list-earthquakes'),
    path("nearby/", nearby_earthquakes, name="nearby-earthquakes"),
    path("stats/", earthquake_stats, name="earthquake-stats"),
]