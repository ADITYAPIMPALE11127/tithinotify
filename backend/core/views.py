"""
Read-only API views + internal dispatch for TithiNotify.

STEP 12: GET /api/calendar, /api/cities
STEP 13: POST /internal/dispatch (shared-secret, SentLog idempotent)
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from django.conf import settings
from django.utils import timezone
import datetime as dt

from .calendar_data import load_calendar
from .dispatch import compute_dispatch, _ist_today


@api_view(["GET"])
def calendar_view(request):
    cal = load_calendar()
    city_key = request.query_params.get("city")

    if city_key:
        cities = cal.get("cities", {})
        if city_key not in cities:
            return Response(
                {"detail": f"unknown city '{city_key}'"},
                status=status.HTTP_404_NOT_FOUND,
            )
        payload = {
            "schema_version": cal["schema_version"],
            "year": cal["year"],
            "timezone": cal["timezone"],
            "city_key": city_key,
            "city": cities[city_key],
            "observance_meta": cal["observance_meta"],
            "festival_meta": cal["festival_meta"],
        }
        return Response(payload)

    return Response(cal)


@api_view(["GET"])
def cities_view(request):
    cal = load_calendar()
    out = [
        {"key": k, "name": c["name"], "lat": c["lat"], "lon": c["lon"]}
        for k, c in cal["cities"].items()
    ]
    out.sort(key=lambda x: x["key"])
    return Response({"cities": out})


@api_view(["POST"])
def dispatch_view(request):
    """
    POST /internal/dispatch
      Headers: X-Internal-Secret: <value of settings.INTERNAL_SECRET>
      Body (optional): {"date": "YYYY-MM-DD"}   # override IST today for tests

    Returns:
      {"date": "YYYY-MM-DD", "count": N, "items": [...]}
    """
    secret = request.headers.get("X-Internal-Secret", "")
    expected = getattr(settings, "INTERNAL_SECRET", "")
    if not expected:
        # Server misconfiguration: refuse rather than allow.
        return Response(
            {"detail": "internal secret not configured"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    if secret != expected:
        return Response(
            {"detail": "invalid internal secret"},
            status=status.HTTP_403_FORBIDDEN,
        )

    # Optional date override (for tests / manual runs)
    date_str = (request.data or {}).get("date")
    if date_str:
        try:
            today = dt.date.fromisoformat(date_str)
        except ValueError:
            return Response(
                {"detail": f"invalid date '{date_str}' (use YYYY-MM-DD)"},
                status=status.HTTP_400_BAD_REQUEST,
            )
    else:
        today = _ist_today()

    items = compute_dispatch(today=today)
    return Response({
        "date": today.isoformat(),
        "count": len(items),
        "items": items,
    })