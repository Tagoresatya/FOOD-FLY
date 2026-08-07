from django.contrib import admin
from .models import Restaurant, MenuItem, Favorite, Review 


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




@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "restaurant",
        "user",
        "rating",
        "created_at",
    )

    list_filter = (
        "rating",
        "created_at",
        "restaurant",
    )

    search_fields = (
        "restaurant__name",
        "user__username",
        "review",
    )

    ordering = ("-created_at",)


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "restaurant",
        "created_at",
    )

    list_filter = (
        "created_at",
    )

    search_fields = (
        "user__username",
        "restaurant__name",
    )

    ordering = (
        "-created_at",
    )