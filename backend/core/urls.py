from django.urls import path

from . import views

urlpatterns = [
    path("calendar", views.calendar_view, name="api-calendar"),
    path("cities", views.cities_view, name="api-cities"),
]