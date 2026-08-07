from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Cart, CartItem
from restaurants.models import MenuItem
from django.contrib import messages


@login_required
def add_to_cart(request, item_id):

    menu_item = get_object_or_404(MenuItem, id=item_id)

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    # Check if cart already has items
    existing_item = cart.items.first()

    if existing_item:

        existing_restaurant = existing_item.menu_item.restaurant

        if existing_restaurant != menu_item.restaurant:

            return render(
                request,
                "cart/cart_conflict.html",
                {
                    "new_item": menu_item,
                    "old_restaurant": existing_restaurant,
                },
            ) 

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        menu_item=menu_item
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, f"{menu_item.name} added to cart!")

    return redirect(
        "restaurants:restaurant_detail",
        id=menu_item.restaurant.id
    )  



@login_required
def replace_cart(request, item_id):

    menu_item = get_object_or_404(MenuItem, id=item_id)

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    # Remove all existing items
    cart.items.all().delete()

    # Add the new item
    CartItem.objects.create(
        cart=cart,
        menu_item=menu_item,
        quantity=1
    )

    return redirect("cart")  

@login_required
def increase_quantity(request, item_id):

    cart = get_object_or_404(Cart, user=request.user)

    cart_item = get_object_or_404(
        CartItem,
        cart=cart,
        menu_item_id=item_id
    )

    cart_item.quantity += 1
    cart_item.save()

    return redirect("cart")


@login_required
def decrease_quantity(request, item_id):

    cart = get_object_or_404(Cart, user=request.user)

    cart_item = get_object_or_404(
        CartItem,
        cart=cart,
        menu_item_id=item_id
    )

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()

    return redirect("cart")  


@login_required
def remove_item(request, item_id):

    cart = get_object_or_404(
        Cart,
        user=request.user
    )

    cart_item = get_object_or_404(
        CartItem,
        cart=cart,
        menu_item_id=item_id
    )

    cart_item.delete()

    return redirect("cart")  









@login_required
def cart_view(request):

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    items = cart.items.all()

    subtotal = sum(
        item.total_price for item in items
    )

    delivery_fee = 40 if items else 0

    total = subtotal + delivery_fee

    context = {
        "cart": cart,
        "items": items,
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "total": total,
    }

    return render(
        request,
        "cart/cart.html",
        context
    )     