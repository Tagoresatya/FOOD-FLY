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

    return render(
        request,
        "restaurants/search_results.html",
        {
            "query": query,
            "restaurants": restaurants,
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