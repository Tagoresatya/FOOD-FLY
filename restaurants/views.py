from django.shortcuts import render, get_object_or_404
from .models import Restaurant
from django.db.models import Q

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


def search_restaurants(request):

    query = request.GET.get("q", "").strip()

    restaurants = Restaurant.objects.none()

    if query:

        restaurants = Restaurant.objects.filter(

            Q(name__icontains=query) |

            Q(cuisine__icontains=query) |

            Q(menu_items__name__icontains=query) |

            Q(menu_items__category__icontains=query)

        ).distinct()

    context = {
        "query": query,
        "restaurants": restaurants,
    }

    return render(
        request,
        "restaurants/search_results.html",
        context
    )      