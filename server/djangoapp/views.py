import json
import logging
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .restapis import analyze_review_sentiments, get_request, post_review
from .models import CarModel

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
            {
                "status": 502,
                "dealers": [],
                "error": "Dealership backend unavailable",
            },
            status=502,
        )


@require_http_methods(["GET"])
def get_dealer_details(request, dealer_id):
    try:
        dealer = get_request(f"/fetchDealer/{dealer_id}")
        return JsonResponse({"status": 200, "dealer": dealer})
    except Exception:
        logger.exception("Unable to retrieve dealership %s", dealer_id)
        return JsonResponse({"status": 502,
                             "dealer": [],
                             "error": "Dealership backend unavailable"},
                            status=502)


@require_http_methods(["GET"])
def get_dealer_reviews(request, dealer_id):
    try:
        reviews = get_request(f"/fetchReviews/dealer/{dealer_id}")
        for review in reviews:
            sentiment = analyze_review_sentiments(review.get("review", ""))
            review["sentiment"] = sentiment["sentiment"]
        return JsonResponse({"status": 200, "reviews": reviews})
    except Exception:
        logger.exception(
            "Unable to retrieve or analyze reviews for dealership %s",
            dealer_id)
        return JsonResponse({"status": 502, "reviews": [],
                            "error": "Review service unavailable"}, status=502)


@csrf_exempt
@require_http_methods(["POST"])
def add_review(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"status": 403, "message": "Unauthorized"}, status=403)
    try:
        data = json.loads(request.body or b"{}")
        result = post_review(data)
        return JsonResponse({"status": 200, "review": result})
    except (ValueError, TypeError):
        return JsonResponse(
            {"status": 400, "message": "Invalid JSON request"}, status=400)
    except Exception:
        logger.exception("Unable to post dealership review")
        return JsonResponse(
            {"status": 502, "message": "Error in posting review"}, status=502)


@require_http_methods(["GET"])
def get_cars(request):
    car_models = CarModel.objects.select_related("car_make").all()
    cars = [
        {"CarModel": car_model.name, "CarMake": car_model.car_make.name}
        for car_model in car_models
    ]
    return JsonResponse({"CarModels": cars})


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
            return JsonResponse(
                {"error": "All fields are required."}, status=400)
        if User.objects.filter(username=username).exists():
            return JsonResponse(
                {"error": "Username already exists."}, status=409)
        if User.objects.filter(email=email).exists():
            return JsonResponse(
                {"error": "Email already registered."}, status=409)
        user = User.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password)
        return JsonResponse(
            {"userName": user.username, "status": "Registered"}, status=201)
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
            return JsonResponse(
                {
                    "userName": username or "",
                    "error": "Invalid username or password.",
                },
                status=401,
            )
        login(request, user)
        return JsonResponse(
            {"userName": user.username, "status": "Authenticated"})
    except (ValueError, TypeError):
        return JsonResponse({"error": "Invalid JSON request."}, status=400)


@require_http_methods(["GET", "POST"])
def logout_request(request):
    username = request.user.username if request.user.is_authenticated else ""
    logout(request)
    return JsonResponse({"status": "Logged out", "userName": username})
