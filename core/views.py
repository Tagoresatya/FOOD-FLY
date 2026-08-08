from django.shortcuts import render
from django.db.models import Avg, Count
from restaurants.models import Restaurant, Favorite


def home(request):

    restaurants = Restaurant.objects.annotate(
        average_rating=Avg("reviews__rating"),
        review_count=Count("reviews")
    )           

    favorite_ids = []

    if request.user.is_authenticated:
        favorite_ids = Favorite.objects.filter(
            user=request.user
        ).values_list("restaurant_id", flat=True)

    context = {
        "restaurants": restaurants,
        "favorite_ids": favorite_ids,
    }

    return render(
        request,
        "home.html",
        context
    )           