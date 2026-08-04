from django.urls import path
from . import views

urlpatterns = [

    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Profile
    path("profile/", views.profile, name="profile"),

    # Addresses
    path("addresses/", views.manage_addresses, name="manage_addresses"),
    path("addresses/add/", views.add_address, name="add_address"),
    path("addresses/edit/<int:pk>/", views.edit_address, name="edit_address"),
    path("addresses/delete/<int:pk>/", views.delete_address, name="delete_address"),

]   