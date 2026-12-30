from django.contrib import admin

from .models import City, Preference, Subscription, SentLog, Override, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "is_active", "is_staff", "created_at")


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ("key", "name", "lat", "lon")


@admin.register(Preference)
class PreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "city", "default_lead_days", "push_enabled")


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "observance_key", "lead_days", "enabled")


@admin.register(SentLog)
class SentLogAdmin(admin.ModelAdmin):
    list_display = ("subscription", "occasion_key", "occasion_date",
                    "lead_day", "success", "dispatched_at")


@admin.register(Override)
class OverrideAdmin(admin.ModelAdmin):
    list_display = ("city", "observance_key", "date")