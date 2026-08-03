from django.shortcuts import render, get_object_or_404
from .models import Restaurant

def restaurant_detail(request, id):

    restaurant = get_object_or_404(
        Restaurant,
        id=id
    )

    menu_items = restaurant.menu_items.filter(
        is_available=True 
    )      

    context = {
        "restaurant": restaurant,
        "menu_items": menu_items,
    }

    return render(
        request,
        "restaurants/restaurant_detail.html",
        context
    ) 