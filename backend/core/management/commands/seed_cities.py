"""
Seed City rows from fixtures/cities.yaml. Idempotent — safe to re-run.

Usage:
    python manage.py seed_cities
"""
from pathlib import Path

import yaml
from django.conf import settings
from django.core.management.base import BaseCommand

from core.models import City


class Command(BaseCommand):
    help = "Seed City rows from fixtures/cities.yaml."

    def handle(self, *args, **opts):
        cities_file = settings.REPO_ROOT / "fixtures" / "cities.yaml"
        with open(cities_file, encoding="utf-8") as f:
            cities = yaml.safe_load(f)["cities"]

        created, updated = 0, 0
        for key, c in cities.items():
            obj, was_created = City.objects.update_or_create(
                key=key,
                defaults={"name": c["name"], "lat": c["lat"], "lon": c["lon"]},
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(self.style.SUCCESS(
            f"seed_cities: created={created} updated={updated} "
            f"(total={City.objects.count()})"
        ))