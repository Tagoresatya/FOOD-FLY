from django.urls import path
from . import views


app_name = "restaurants"
  

urlpatterns = [
    path(
        "search/",
        views.search_restaurants,
        name="search_restaurants"
    ),

    path(
        "<int:id>/",
        views.restaurant_detail,
        name="restaurant_detail"
    ),
 

    path(
    "restaurant/<int:restaurant_id>/review/",
    views.review_restaurant,
    name="review_restaurant",
    ),


    path(
    "review/<int:review_id>/delete/",
    views.delete_review,
    name="delete_review",
    ),


    path(
    "favorite/<int:restaurant_id>/",
    views.toggle_favorite,
    name="toggle_favorite",
    ),


    path(
    "favorites/",
    views.my_favorites,
    name="my_favorites",
),         

 
]                             