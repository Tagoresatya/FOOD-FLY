from django.contrib import admin
from .models import Restaurant, MenuItem


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "cuisine",
        "rating",
        "delivery_time",
        "delivery_fee",
        "is_open",
    )

    list_filter = ("is_open", "cuisine")

    search_fields = ("name", "cuisine")


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "restaurant",
        "category",
        "price",
        "is_available",
    )

    list_filter = (
        "restaurant",
        "category",
        "is_available",
    )

    search_fields = (
        "name",
        "restaurant__name",
    )