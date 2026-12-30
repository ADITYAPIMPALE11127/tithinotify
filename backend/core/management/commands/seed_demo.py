"""
Seed a demo user + subscription so dispatch can be smoke-tested.

Usage:
    python manage.py seed_demo
Creates (idempotent):
  - user: demo@tithinotify.local
  - preference: city=pune, default_lead_days=[1, 0]
  - subscription: sankashti, lead_days=None (uses default)
  - subscription: ganesh_chaturthi, lead_days=[2, 1, 0]
"""
from django.core.management.base import BaseCommand

from core.models import City, Preference, Subscription, User


class Command(BaseCommand):
    help = "Seed a demo user + subscriptions for dispatch smoke tests."

    def handle(self, *args, **opts):
        user, created = User.objects.get_or_create(
            email="demo@tithinotify.local",
            defaults={"is_active": True},
        )
        if created:
            user.set_password("demo")
            user.save()

        pune = City.objects.get(key="pune")
        pref, _ = Preference.objects.update_or_create(
            user=user,
            defaults={
                "city": pune,
                "default_lead_days": [1, 0],
                "push_enabled": True,
            },
        )

        Subscription.objects.update_or_create(
            user=user, observance_key="sankashti",
            defaults={"lead_days": None, "enabled": True},
        )
        Subscription.objects.update_or_create(
            user=user, observance_key="ganesh_chaturthi",
            defaults={"lead_days": [2, 1, 0], "enabled": True},
        )
        self.stdout.write(self.style.SUCCESS(
            f"seed_demo: user={user.email}, city={pune.key}, "
            f"subs={Subscription.objects.filter(user=user).count()}"
        ))