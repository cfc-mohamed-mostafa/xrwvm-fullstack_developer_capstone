import json
import logging
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .restapis import get_request

logger = logging.getLogger(__name__)


@require_http_methods(["GET"])
def get_dealerships(request, state="All"):
    endpoint = "/fetchDealers" if state == "All" else f"/fetchDealers/{state}"
    try:
        dealerships = get_request(endpoint)
        return JsonResponse({"status": 200, "dealers": dealerships})
    except Exception:
        logger.exception("Unable to retrieve dealerships from Express backend")
        return JsonResponse(
            {"status": 502, "dealers": [], "error": "Dealership backend unavailable"},
            status=502,
        )


@csrf_exempt
@require_http_methods(["POST"])
def registration(request):
    try:
        data = json.loads(request.body or b"{}")
        username = data.get("userName") or data.get("username")
        first_name = data.get("firstName", "")
        last_name = data.get("lastName", "")
        email = data.get("email", "")
        password = data.get("password", "")
        if not all([username, first_name, last_name, email, password]):
            return JsonResponse({"error": "All fields are required."}, status=400)
        if User.objects.filter(username=username).exists():
            return JsonResponse({"error": "Username already exists."}, status=409)
        if User.objects.filter(email=email).exists():
            return JsonResponse({"error": "Email already registered."}, status=409)
        user = User.objects.create_user(username=username, first_name=first_name,
                                        last_name=last_name, email=email, password=password)
        return JsonResponse({"userName": user.username, "status": "Registered"}, status=201)
    except (ValueError, TypeError):
        return JsonResponse({"error": "Invalid JSON request."}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def login_user(request):
    try:
        data = json.loads(request.body or b"{}")
        username = data.get("userName") or data.get("username")
        password = data.get("password")
        user = authenticate(request, username=username, password=password)
        if user is None:
            return JsonResponse({"userName": username or "", "error": "Invalid username or password."}, status=401)
        login(request, user)
        return JsonResponse({"userName": user.username, "status": "Authenticated"})
    except (ValueError, TypeError):
        return JsonResponse({"error": "Invalid JSON request."}, status=400)

@require_http_methods(["GET", "POST"])
def logout_request(request):
    username = request.user.username if request.user.is_authenticated else ""
    logout(request)
    return JsonResponse({"status": "Logged out", "userName": username})
