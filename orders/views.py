from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
 

from cart.models import Cart, CartItem
from accounts.models import Address
from restaurants.models import MenuItem

from .models import Order, OrderItem

from django.conf import settings
import razorpay
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.urls import reverse
from checkout.models import Coupon
from django.utils import timezone


client = razorpay.Client(
    auth=(
        settings.RAZORPAY_KEY_ID,
        settings.RAZORPAY_KEY_SECRET,
    )
)

 

def create_foodfly_order(

    user,
    cart,
    address,
    payment_method,
    payment_status="PENDING",

    razorpay_order_id=None,
    razorpay_payment_id=None,
    razorpay_signature=None,

    coupon=None,

):

    items = cart.items.all()

    subtotal = sum(
        item.total_price for item in items
    )

    delivery_fee = Decimal("40.00")

    platform_fee = Decimal("10.00")

    gst = (
        subtotal * Decimal("0.05")
    ).quantize(
        Decimal("0.01")
    )

    discount = Decimal("0.00")

    # Calculate coupon discount
    if coupon:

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

    total = (
        subtotal
        + delivery_fee
        + platform_fee
        + gst
        - discount
    )

    restaurant = items.first().menu_item.restaurant

    order = Order.objects.create(

        user=user,

        restaurant=restaurant,

        full_name=address.full_name,
        phone=address.phone,
        house_no=address.house_no,
        area=address.area,
        landmark=address.landmark,
        city=address.city,
        state=address.state,
        pincode=address.pincode,

        subtotal=subtotal,
        delivery_fee=delivery_fee,
        platform_fee=platform_fee,
        gst=gst,
        discount=discount,
        total=total,

        payment_method=payment_method,
        payment_status=payment_status,

        razorpay_order_id=razorpay_order_id,
        razorpay_payment_id=razorpay_payment_id,
        razorpay_signature=razorpay_signature,

        order_status="PLACED",

    )

    for item in items:

        OrderItem.objects.create(

            order=order,

            menu_item=item.menu_item,

            item_name=item.menu_item.name,

            item_price=item.menu_item.price,

            quantity=item.quantity,

            item_image=item.menu_item.image,

        )

    cart.items.all().delete()

    return order        




@login_required(login_url="login")
def place_order(request):

    if request.method != "POST":
        return redirect("checkout")

    cart = Cart.objects.filter(
        user=request.user
    ).first()

    if not cart or not cart.items.exists():

        messages.error(
            request,
            "Your cart is empty."
        )

        return redirect("cart")

    address = Address.objects.filter(
        user=request.user,
        is_default=True
    ).first()

    if address is None:
        address = Address.objects.filter(
            user=request.user
        ).first()

    if address is None:

        messages.error(
            request,
            "Please add a delivery address."
        )

        return redirect("add_address")

    payment_method = request.POST.get(
        "payment_method",
        "COD"
    )

    # Get applied coupon
    coupon = None

    coupon_code = request.POST.get(
        "coupon_code",
        ""
    ).strip().upper()

    if coupon_code:

        try:
            coupon = Coupon.objects.get(
                code=coupon_code,
                active=True
            )

            now = timezone.now()

            if not (
                now >= coupon.valid_from
                and now <= coupon.valid_until
            ):
                coupon = None

        except Coupon.DoesNotExist:

            coupon = None

    # -----------------------------
    # COD PAYMENT
    # -----------------------------

    if payment_method == "COD":

        order = create_foodfly_order(
            user=request.user,
            cart=cart,
            address=address,
            payment_method="COD",
            coupon=coupon,
        )

        return redirect(
            "orders:order_success",
            order_id=order.id,
        )

    # -----------------------------
    # ONLINE PAYMENT - RAZORPAY
    # -----------------------------

    items = cart.items.all()

    subtotal = sum(
        item.total_price for item in items
    )

    delivery_fee = Decimal("40.00")

    platform_fee = Decimal("10.00")

    gst = (
        subtotal * Decimal("0.05")
    ).quantize(
        Decimal("0.01")
    )

    discount = Decimal("0.00")

    # Calculate coupon discount
    if coupon:

        if subtotal >= coupon.minimum_order_amount:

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

        else:

            coupon = None

    total = (
        subtotal
        + delivery_fee
        + platform_fee
        + gst
        - discount
    )

    # Save checkout information
    request.session["checkout_data"] = {
        "address_id": address.id,
        "payment_method": payment_method,
        "coupon_code": coupon.code if coupon else "",
    }

    # Create Razorpay order
    razorpay_order = client.order.create({
        "amount": int(total * 100),
        "currency": "INR",
    })

    print(razorpay_order)

    return render(
        request,
        "orders/payment.html",
        {
            "razorpay_order_id": razorpay_order["id"],
            "razorpay_amount": razorpay_order["amount"],
            "razorpay_currency": razorpay_order["currency"],
            "payment_method": payment_method,
            "razorpay_key": settings.RAZORPAY_KEY_ID,
        }
    ) 

    


@csrf_exempt
@login_required(login_url="login")
def verify_payment(request):

    if request.method != "POST":
        return JsonResponse({
            "success": False,
            "message": "Invalid request",
        })

    razorpay_order_id = request.POST.get(
        "razorpay_order_id"
    )

    razorpay_payment_id = request.POST.get(
        "razorpay_payment_id"
    )

    razorpay_signature = request.POST.get(
        "razorpay_signature"
    )

    try:

        client.utility.verify_payment_signature({
            "razorpay_order_id": razorpay_order_id,
            "razorpay_payment_id": razorpay_payment_id,
            "razorpay_signature": razorpay_signature,
        })

    except Exception:

        return JsonResponse({
            "success": False,
            "message": "Signature verification failed",
        })

    checkout_data = request.session.get(
        "checkout_data"
    )

    if not checkout_data:

        return JsonResponse({
            "success": False,
            "message": "Checkout session expired",
        })

    cart = Cart.objects.filter(
        user=request.user
    ).first()

    if not cart or not cart.items.exists():

        return JsonResponse({
            "success": False,
            "message": "Cart is empty",
        })

    address = get_object_or_404(
        Address,
        id=checkout_data["address_id"],
        user=request.user,
    )

    # Get applied coupon
    coupon = None

    coupon_code = checkout_data.get(
        "coupon_code",
        ""
    )

    if coupon_code:

        try:

            coupon = Coupon.objects.get(
                code=coupon_code,
                active=True
            )

        except Coupon.DoesNotExist:

            coupon = None

    # Create order
    order = create_foodfly_order(
        user=request.user,
        cart=cart,
        address=address,
        payment_method="ONLINE",
        coupon=coupon,
    )

    # Save Razorpay payment details
    order.razorpay_order_id = razorpay_order_id

    order.razorpay_payment_id = razorpay_payment_id

    order.razorpay_signature = razorpay_signature

    order.payment_status = "PAID"

    order.save()

    # Clear checkout session
    del request.session["checkout_data"]

    return JsonResponse({
        "success": True,
        "redirect_url": reverse(
            "orders:order_success",
            kwargs={
                "order_id": order.id
            },
        ),
    }) 



 

@login_required(login_url="login")
def order_success(request, order_id):

    order = Order.objects.get(
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "orders/order_success.html",
        {
            "order": order
        }
    )


@login_required(login_url="login")
def my_orders(request):

    orders = Order.objects.filter(
    user=request.user
    ).prefetch_related("items", "restaurant")

    return render(
        request,
        "orders/my_orders.html",
        {
            "orders": orders
        }
    )  
     

@login_required(login_url="login")
def order_detail(request, order_id):

    order = Order.objects.prefetch_related(
        "items"
    ).get(
        id=order_id,
        user=request.user
    )

    status_order = [
        "PLACED",
        "CONFIRMED",
        "PREPARING",
        "OUT_FOR_DELIVERY",
        "DELIVERED",
    ]

    current_index = (
        status_order.index(order.order_status)
        if order.order_status in status_order
        else -1
    )

    progress = int(((current_index + 1) / len(status_order)) * 100)

    if order.order_status == "CANCELLED":
        progress = 0

    is_delivered = order.order_status == "DELIVERED"

    return render(
        request,
        "orders/order_detail.html",
        {
            "order": order,
            "status_order": status_order,
            "current_index": current_index,
            "progress": progress,
            "is_delivered": is_delivered,
        }
    )                     


def reorder_order(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    order_items = order.items.select_related(
        "menu_item",
        "menu_item__restaurant"
    )

    if not order_items.exists():
        messages.error(
            request,
            "This order has no items."
        )
        return redirect(
            "orders:order_detail",
            order_id=order.id
        )

    previous_restaurant = (
        order_items.first()
        .menu_item
        .restaurant
    )

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    cart_items = cart.items.select_related(
        "menu_item__restaurant"
    )


@login_required
def reorder_order(request, order_id):

    # Fetch the order belonging to the logged-in user
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    # Get all items from this order
    order_items = order.items.select_related(
        "menu_item",
        "menu_item__restaurant"
    )

    # If somehow the order has no items
    if not order_items.exists():
        messages.error(
            request,
            "This order has no items."
        )
        return redirect(
            "orders:order_detail",
            order_id=order.id
        )

    # Get the restaurant of this order
    order_restaurant = order_items.first().menu_item.restaurant

    # Get or create the user's cart
    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    # Get current cart items
    cart_items = cart.items.select_related(
        "menu_item__restaurant"
    )
   
    # Check if cart already has items
    existing_item =cart.items.first()

    if existing_item:

        existing_restaurant = existing_item.menu_item.restaurant

        if existing_restaurant != order_restaurant:

            return render(
                request,
                "cart/cart_conflict.html",
                {
                "new_item": order_items.first().menu_item,
                "old_restaurant": existing_restaurant,
                },
            )

    for order_item in order_items:

        cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        menu_item=order_item.menu_item,
        )

        if not created:
            cart_item.quantity += order_item.quantity
        else:
            cart_item.quantity = order_item.quantity

        cart_item.save()

    messages.success(
    request,
    "Items added to your cart successfully!"
    )

    messages.success(
    request,
    "Items added to your cart successfully!"
)

    return redirect("cart")     

     