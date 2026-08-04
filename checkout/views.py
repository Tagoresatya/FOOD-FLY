from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from cart.models import Cart
from accounts.models import Address
from decimal import Decimal


@login_required(login_url="login")
def checkout_view(request):

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    items = cart.items.all()

    if not items:
        return redirect("cart")

    subtotal = sum(
        item.total_price for item in items
    )

    delivery_fee = 40

    platform_fee = 10

    gst = (subtotal * Decimal("0.05")).quantize(Decimal("0.01")) 

    total = (
        subtotal
        + delivery_fee
        + platform_fee
        + gst
    )

    default_address = Address.objects.filter(
        user=request.user,
        is_default=True
    ).first()

    if default_address is None:

        default_address = Address.objects.filter(
            user=request.user
        ).first()

    context = {

        "items": items,

        "subtotal": subtotal,

        "delivery_fee": delivery_fee,

        "platform_fee": platform_fee,

        "gst": gst,

        "total": total,

        "default_address": default_address,

    }

    return render(
        request,
        "checkout/checkout.html",
        context
    ) 