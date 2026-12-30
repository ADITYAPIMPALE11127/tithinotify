"""Root URL configuration."""
from django.contrib import admin
from django.urls import include, path

from core.views import dispatch_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("core.urls")),
    path("internal/dispatch", dispatch_view, name="internal-dispatch"),
]