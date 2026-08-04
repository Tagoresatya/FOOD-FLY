from urllib import request

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required


from .models import Address
from .forms import AddressForm


def register(request):

    if request.method == "POST":

        first_name = request.POST["first_name"]
        username = request.POST["username"]
        email = request.POST["email"]
        password1 = request.POST["password1"]
        password2 = request.POST["password2"]

        # Password match
        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        # Username exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("register")

        # Email exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("register")

        # Create user
        User.objects.create_user(
            first_name=first_name,
            username=username,
            email=email,
            password=password1,
        )

        messages.success(request, "Registration successful! Please login.")
        return redirect("login")

    return render(request, "accounts/register.html")


def login_view(request):

    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(request, "Login Successful!")

            return redirect("home")

        else:

            messages.error(request, "Invalid Username or Password")

            return redirect("login")

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect("home")


@login_required(login_url="login")
def profile(request):
    return render(request, "profile.html")

@login_required(login_url="login")
def add_address(request):

    if request.method == "POST":

        form = AddressForm(request.POST)

        if form.is_valid():

            address = form.save(commit=False)

            address.user = request.user

            # Only one default address
            if address.is_default:
                Address.objects.filter(user=request.user).update(is_default=False)

            address.save()

            messages.success(request, "Address added successfully!")

            return redirect("manage_addresses")

    else:

        form = AddressForm()

    return render(
        request,
        "accounts/add_address.html",
        {
            "form": form
        }
    )


@login_required(login_url="login")
def manage_addresses(request):

    addresses = Address.objects.filter(user=request.user)

    return render(
        request,
        "accounts/manage_addresses.html",
        {
            "addresses": addresses
        }
    )


@login_required(login_url="login")
def edit_address(request, pk):

    address = Address.objects.get(
        id=pk,
        user=request.user
    )

    if request.method == "POST":

        form = AddressForm(request.POST, instance=address)

        if form.is_valid():

            updated_address = form.save(commit=False)

            if updated_address.is_default:
                Address.objects.filter(
                    user=request.user
                ).exclude(id=address.id).update(is_default=False)

            updated_address.save()

            messages.success(request, "Address updated successfully!")

            return redirect("manage_addresses")

    else:

        form = AddressForm(instance=address)

    return render(
        request,
        "accounts/add_address.html",
        {
            "form": form,
            "edit": True
        }
    )


@login_required(login_url="login")
def delete_address(request, pk):

    address = Address.objects.get(
        id=pk,
        user=request.user
    )

    if address.is_default:
        messages.error(
        request,
        "Default address cannot be deleted."
    )
    else:
        address.delete()
        messages.success(
        request,
        "Address deleted successfully!"
    )

    messages.success(request, "Address deleted successfully!")

    return redirect("manage_addresses")