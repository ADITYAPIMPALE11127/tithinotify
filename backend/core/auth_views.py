"""
STEP 14: minimal auth endpoints.

- POST /api/login     {email, password} -> 200 + session cookie
- POST /api/logout    -> 200, clears session
- GET  /api/me        -> current user + preferences + subscriptions
- DELETE /api/account -> wipe user + pref + subs + sent logs
"""
from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import Preference, Subscription, SentLog, User


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    email = (request.data or {}).get("email", "").strip().lower()
    password = (request.data or {}).get("password", "")
    if not email or not password:
        return Response(
            {"detail": "email and password required"},
            status=status.HTTP_400_BAD_REQUEST,
        )
    user = authenticate(request, username=email, password=password)
    if user is None:
        return Response(
            {"detail": "invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    login(request, user)
    return Response({"email": user.email, "id": user.id})


@api_view(["POST"])
@permission_classes([AllowAny])
def logout_view(request):
    logout(request)
    return Response({"detail": "logged out"})


def _serialize_user(user) -> dict:
    """User + preference + subscriptions in one shape."""
    try:
        pref = user.preference
        pref_data = {
            "city": pref.city.key,
            "city_name": pref.city.name,
            "default_lead_days": pref.default_lead_days,
            "timezone": pref.timezone,
            "push_enabled": pref.push_enabled,
        }
    except Preference.DoesNotExist:
        pref_data = None

    subs = [
        {
            "observance_key": s.observance_key,
            "lead_days": s.lead_days,
            "enabled": s.enabled,
        }
        for s in user.subscriptions.all().order_by("observance_key")
    ]

    return {
        "id": user.id,
        "email": user.email,
        "preference": pref_data,
        "subscriptions": subs,
    }


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me_view(request):
    return Response(_serialize_user(request.user))


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def account_view(request):
    """
    Wipe the authenticated user and all their data.
    Returns 204 No Content.

    Deletes (in order, via cascade):
      - SentLog rows (cascade from Subscription)
      - Subscription rows
      - Preference row
      - User row
    """
    user = request.user
    with transaction.atomic():
        # Explicit deletes so the cascade order is obvious and predictable.
        SentLog.objects.filter(subscription__user=user).delete()
        Subscription.objects.filter(user=user).delete()
        Preference.objects.filter(user=user).delete()
        user.delete()
    logout(request)
    return Response(status=status.HTTP_204_NO_CONTENT)