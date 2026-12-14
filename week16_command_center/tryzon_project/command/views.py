from django.http import JsonResponse
from django.shortcuts import render


def get_shop_data():
    # One place for the numbers, so the JSON endpoint and the web page always match
    return {
        "status": "online",
        "shop": "TryzonGuild",
        "orders_today": 21,
        "open_repairs": 7,
        "low_stock_items": 4,
    }


def status(request):
    return JsonResponse(get_shop_data())


def dashboard(request):
    return render(request, "dashboard.html", {"data": get_shop_data()})