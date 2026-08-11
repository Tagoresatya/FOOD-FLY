from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from cart.models import Cart
from accounts.models import Address
from .models import Coupon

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

    delivery_fee = Decimal("40")
    platform_fee = Decimal("10")

    gst = (
        subtotal * Decimal("0.05")
    ).quantize(Decimal("0.01"))

    discount = Decimal("0")
    coupon = None
    coupon_message = None

    # Apply coupon
    if request.method == "POST":

        coupon_code = request.POST.get("coupon_code", "").strip().upper()

        if coupon_code:

            try:
                coupon = Coupon.objects.get(
                    code=coupon_code
                )

                now = timezone.now()

                if not coupon.active:

                    coupon_message = "This coupon is inactive."
                    coupon = None

                elif now < coupon.valid_from:

                    coupon_message = "This coupon is not active yet."
                    coupon = None

                elif now > coupon.valid_until:

                    coupon_message = "This coupon has expired."
                    coupon = None

                elif subtotal < coupon.minimum_order_amount:

                    coupon_message = (
                        f"Minimum order amount is ₹{coupon.minimum_order_amount}."
                    )
                    coupon = None

                else:

                    if coupon.discount_type == "PERCENT":

                        discount = (
                            subtotal
                            * coupon.discount_value
                            / Decimal("100")
                        )

                        if coupon.max_discount:
                            discount = min(
                                discount,
                                coupon.max_discount
                            )

                    else:

                        discount = coupon.discount_value

                    discount = min(
                        discount,
                        subtotal
                    )

                    discount = discount.quantize(
                        Decimal("0.01")
                    )

                    coupon_message = (
                        f"Coupon {coupon.code} applied successfully!"
                    )

            except Coupon.DoesNotExist:

                coupon_message = "Invalid coupon code."

    total = (
        subtotal
        + delivery_fee
        + platform_fee
        + gst
        - discount
    )

    now = timezone.now()

    available_coupons = Coupon.objects.filter(
    active=True,
    valid_from__lte=now,
    valid_until__gte=now,
    minimum_order_amount__lte=subtotal,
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

        "discount": discount,

        "coupon": coupon,

        "coupon_message": coupon_message,

        "available_coupons": available_coupons,

        "total": total,

        "default_address": default_address,

    }

    return render(
        request,
        "checkout/checkout.html",
        context
    ) 