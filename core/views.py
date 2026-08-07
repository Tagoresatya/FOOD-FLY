from django.shortcuts import render
from django.db.models import Avg, Count
from restaurants.models import Restaurant


def home(request):

    restaurants = Restaurant.objects.annotate(
        average_rating=Avg("reviews__rating"),
        review_count=Count("reviews")
    )

    context = {
        "restaurants": restaurants
    }

    return render(
        request,
        "home.html",
        context
    )  