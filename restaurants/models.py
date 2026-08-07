from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class Restaurant(models.Model):

    name = models.CharField(max_length=100)

    image = models.ImageField(upload_to="restaurants/")

    cuisine = models.CharField(max_length=100)

    address = models.CharField(max_length=255)

    rating = models.DecimalField(max_digits=2, decimal_places=1)

    delivery_time = models.PositiveIntegerField(help_text="Minutes")

    delivery_fee = models.DecimalField(max_digits=6, decimal_places=2, default=0)

    is_open = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name



class MenuItem(models.Model):

    CATEGORY_CHOICES = [
        ("Pizza", "Pizza"),
        ("Burger", "Burger"),
        ("Biryani", "Biryani"),
        ("Chinese", "Chinese"),
        ("Starter", "Starter"),
        ("Dessert", "Dessert"),
        ("Drink", "Drink"),
    ]

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="menu_items"
    )

    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default="Pizza"
    )

    name = models.CharField(max_length=100)

    image = models.ImageField(upload_to="menu/")

    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"



class Review(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews"
    )

    restaurant = models.ForeignKey(
        "Restaurant",
        on_delete=models.CASCADE,
        related_name="reviews"
    )

    rating = models.PositiveSmallIntegerField(
    validators=[
        MinValueValidator(1),
        MaxValueValidator(5)
    ]
    )

    review = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["user", "restaurant"],
                name="one_review_per_user_per_restaurant"
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.restaurant.name} ({self.rating}★)"


class Favorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favorites"
    )

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name="favorited_by"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "restaurant")
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} ❤️ {self.restaurant.name}"