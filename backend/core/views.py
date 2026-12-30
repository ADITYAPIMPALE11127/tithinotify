"""
Read-only API views for TithiNotify.

STEP 12: GET /api/calendar — serves data/calendar.json.
Optional ?city=<key> filter returns a single city's slice.
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .calendar_data import load_calendar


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