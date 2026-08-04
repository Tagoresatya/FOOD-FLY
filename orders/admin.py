from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "user",
        "restaurant",
        "order_status",
        "payment_status",
        "total",
        "created_at",
    )

    list_display_links = (
        "id",
        "user",
    )

    list_filter = (
        "order_status",
        "payment_status",
    )

    search_fields = (
        "user__username",
        "restaurant__name",
    )

    inlines = [OrderItemInline] 