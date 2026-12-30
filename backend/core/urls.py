from django.urls import path

from . import auth_views, views

urlpatterns = [
    path("calendar", views.calendar_view, name="api-calendar"),
    path("cities", views.cities_view, name="api-cities"),
    path("login", auth_views.login_view, name="api-login"),
    path("logout", auth_views.logout_view, name="api-logout"),
    path("me", auth_views.me_view, name="api-me"),
    path("account", auth_views.account_view, name="api-account"),
]