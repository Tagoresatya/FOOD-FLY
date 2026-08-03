from django.shortcuts import render
from restaurants.models import Restaurant


def home(request):

    restaurants = Restaurant.objects.all() 

    context = {
        "restaurants": restaurants
    }

    return render(request, "home.html", context)  