from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages

from .models import Restaurant, Review, Favorite
from django.db.models import Q, Count
from .forms import ReviewForm
from orders.models import Order
from django.db.models import Avg
from django.http import JsonResponse




def search_restaurants(request):
    query = request.GET.get("q", "").strip()
    cuisine = request.GET.get("cuisine", "").strip()
    rating = request.GET.get("rating", "").strip()
    open_now = request.GET.get("open_now", "")
    free_delivery = request.GET.get("free_delivery", "")
    sort = request.GET.get("sort", "").strip()

    restaurants = Restaurant.objects.annotate(
        average_rating=Avg("reviews__rating"),
        review_count=Count("reviews")
    )

    if query:
        restaurants = restaurants.filter(
            Q(name__icontains=query) |
            Q(cuisine__icontains=query) |
            Q(address__icontains=query)
        ).distinct()

    if cuisine:
        restaurants = restaurants.filter(
            cuisine__icontains=cuisine
        )

    if rating:
        try:
            rating_value = float(rating)

            restaurants = restaurants.filter(
                average_rating__gte=rating_value
            )    

        except ValueError:
            pass

    if open_now:
        restaurants = restaurants.filter(
        is_open=True
    )


    if free_delivery:
        restaurants = restaurants.filter(
        delivery_fee=0
    )
        

    if sort == "fastest":
        restaurants = restaurants.order_by(
        "delivery_time"
    )

    elif sort == "slowest":
        restaurants = restaurants.order_by(
        "-delivery_time"
    )

    elif sort == "highest_rating":
        restaurants = restaurants.order_by(
        "-average_rating",
        "delivery_time"
    )

    elif sort == "lowest_rating":
        restaurants = restaurants.order_by(
        "average_rating",
        "delivery_time"
    )

    elif sort == "lowest_fee":
        restaurants = restaurants.order_by(
        "delivery_fee",
        "delivery_time"
    )

    elif sort == "highest_fee":
        restaurants = restaurants.order_by(
        "-delivery_fee",
        "delivery_time"
    )

    else:
        restaurants = restaurants.order_by(
        "-average_rating",
        "delivery_time"
    )

    cuisines = (
        Restaurant.objects
        .values_list("cuisine", flat=True)
        .distinct()
        .order_by("cuisine")
    )

    return render(
        request,
        "restaurants/search_results.html",
        {
            "query": query,
            "restaurants": restaurants,
            "cuisines": cuisines,
            "selected_cuisine": cuisine,
            "selected_rating": rating,
            "open_now": open_now,
            "free_delivery": free_delivery,
            "sort": sort,
        },
    ) 




def restaurant_detail(request, id):

    restaurant = get_object_or_404(
        Restaurant,
        id=id
    )

    menu_items = restaurant.menu_items.filter(
        is_available=True
    )

    reviews = restaurant.reviews.select_related(
        "user"
    ).order_by("-created_at")

    average_rating = reviews.aggregate(
        Avg("rating")
    )["rating__avg"]

    review_count = reviews.count()

    user_review = None

    if request.user.is_authenticated:
        user_review = reviews.filter(
            user=request.user
        ).first()


    # NEW CODE
    is_favorite = False

    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(
            user=request.user,
            restaurant=restaurant
        ).exists()


    context = {
        "restaurant": restaurant,
        "menu_items": menu_items,
        "reviews": reviews,
        "average_rating": average_rating,
        "review_count": review_count,
        "user_review": user_review,
        "is_favorite": is_favorite,
    }

    return render(
        request,
        "restaurants/restaurant_detail.html",
        context
    )


@login_required
def review_restaurant(request, restaurant_id):
    restaurant = get_object_or_404(
        Restaurant,
        id=restaurant_id
    )

    # Check if the user has a delivered order
    has_delivered_order = Order.objects.filter(
        user=request.user,
        restaurant=restaurant,
        order_status="DELIVERED"
    ).exists()

    if not has_delivered_order:
        messages.error(
            request,
            "You can review a restaurant only after a delivered order."
        )
        return redirect("restaurants:restaurant_detail", restaurant.id)

    review = Review.objects.filter(
        user=request.user,
        restaurant=restaurant
    ).first()

    if request.method == "POST":
        form = ReviewForm(
            request.POST,
            instance=review
        )

        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.restaurant = restaurant
            review.save()

            messages.success(
                request,
                "Your review has been saved successfully."
            )  

            return redirect(
                "restaurants:restaurant_detail",
                restaurant.id
            )

    else:
        form = ReviewForm(instance=review)

    return render(
        request,
        "restaurants/review_form.html",
        {
            "restaurant": restaurant,
            "form": form,
            "review": review,
        },
    )



@login_required
def delete_review(request, review_id):
    review = get_object_or_404(
        Review,
        id=review_id,
        user=request.user,
    )

    restaurant_id = review.restaurant.id

    if request.method == "POST":
        review.delete()

        messages.success(
            request,
            "Your review has been deleted successfully."
        )

        return redirect(
            "restaurants:restaurant_detail",
            restaurant_id
        )

    return render(
        request,
        "restaurants/delete_review.html",
        {
            "review": review,
        },
    )     



@login_required
def toggle_favorite(request, restaurant_id):

    restaurant = get_object_or_404(
        Restaurant,
        id=restaurant_id
    )

    favorite = Favorite.objects.filter(
        user=request.user,
        restaurant=restaurant
    )

    if favorite.exists():
        favorite.delete()

        return JsonResponse({
            "success": True,
            "favorited": False,
        })

    Favorite.objects.create(
        user=request.user,
        restaurant=restaurant
    )

    return JsonResponse({
        "success": True,
        "favorited": True,
    }) 


@login_required
def my_favorites(request):

    favorites = Favorite.objects.filter(
        user=request.user
    ).select_related("restaurant")

    return render(
        request,
        "restaurants/my_favorites.html",
        {
            "favorites": favorites,
        }
    )