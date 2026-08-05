from django.urls import path
from . import views


app_name = "orders"

urlpatterns = [

    path(
        "place/",
        views.place_order,
        name="place_order"
    ),

    path(
        "success/<int:order_id>/",
        views.order_success,
        name="order_success"
    ),

    path(
        "my-orders/",
        views.my_orders,
        name="my_orders"
    ),

    path(
    "details/<int:order_id>/",
    views.order_detail,
    name="order_detail"
    ), 


    path(
    "reorder/<int:order_id>/",
    views.reorder_order,
    name="reorder",
    ), 

    path(
    "verify-payment/",
    views.verify_payment,
    name="verify_payment",
    ),

]