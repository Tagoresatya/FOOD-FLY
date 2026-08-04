from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from cart.models import Cart, CartItem
from accounts.models import Address
from restaurants.models import MenuItem

from .models import Order, OrderItem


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

    total = (
        subtotal
        + delivery_fee
        + platform_fee
        + gst
    )

    restaurant = items.first().menu_item.restaurant

    order = Order.objects.create(

        user=request.user,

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
        total=total,

        payment_method="COD",
        payment_status="PENDING",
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

    return redirect("orders:order_success", order_id=order.id)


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

    return render(
        request,
        "orders/order_detail.html",
        {
            "order": order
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

     