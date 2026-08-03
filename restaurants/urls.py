from django.urls import path
from . import views

urlpatterns = [
    path(
        "<int:id>/",
        views.restaurant_detail,
        name="restaurant_detail"
    ),
] 