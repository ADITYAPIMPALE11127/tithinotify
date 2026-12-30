"""
Read-only API views + internal dispatch for TithiNotify.

STEP 12: GET /api/calendar, /api/cities
STEP 13: POST /internal/dispatch (shared-secret, SentLog idempotent)
STEP 14: calendar/cities stay public (explicit AllowAny); dispatch unchanged
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from django.conf import settings
import datetime as dt

from .calendar_data import load_calendar
from .dispatch import compute_dispatch, _ist_today


@api_view(["GET"])
@permission_classes([AllowAny])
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
@permission_classes([AllowAny])
def cities_view(request):
    cal = load_calendar()
    out = [
        {"key": k, "name": c["name"], "lat": c["lat"], "lon": c["lon"]}
        for k, c in cal["cities"].items()
    ]
    out.sort(key=lambda x: x["key"])
    return Response({"cities": out})


@api_view(["POST"])
@permission_classes([AllowAny])
def dispatch_view(request):
    """
    POST /internal/dispatch — NOT under /api/, protected by shared
    secret header X-Internal-Secret (not session auth). AllowAny here
    because DRF's IsAuthenticated default would otherwise reject the
    Cloudflare Worker (which has no session).
    """
    secret = request.headers.get("X-Internal-Secret", "")
    expected = getattr(settings, "INTERNAL_SECRET", "")
    if not expected:
        return Response(
            {"detail": "internal secret not configured"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    if secret != expected:
        return Response(
            {"detail": "invalid internal secret"},
            status=status.HTTP_403_FORBIDDEN,
        )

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