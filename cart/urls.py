from django.urls import path
from . import views

urlpatterns = [
    path("add/<int:item_id>/", views.add_to_cart, name="add_to_cart"),
    path("", views.cart_view, name="cart"),

    path(
    "replace/<int:item_id>/",
    views.replace_cart,
    name="replace_cart",
    ),

    path(
    "increase/<int:item_id>/",
    views.increase_quantity,
    name="increase_quantity",
),

path(
    "decrease/<int:item_id>/",
    views.decrease_quantity,
    name="decrease_quantity",
), 

path(
    "remove/<int:item_id>/",
    views.remove_item,
    name="remove_item",
), 

]