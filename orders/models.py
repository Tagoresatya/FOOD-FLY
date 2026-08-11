from django.db import models
from django.contrib.auth.models import User
from restaurants.models import Restaurant

from restaurants.models import MenuItem


class Order(models.Model):

    PAYMENT_METHODS = (
        ("COD", "Cash on Delivery"),
        ("ONLINE", "Online Payment"),
    )

    PAYMENT_STATUS = (
        ("PENDING", "Pending"),
        ("PAID", "Paid"),
    )


    razorpay_order_id = models.CharField(
    max_length=200,
    blank=True,
    null=True
    )

    razorpay_payment_id = models.CharField(
    max_length=200,
    blank=True,
    null=True
    )

    razorpay_signature = models.CharField(
    max_length=500,
    blank=True,
    null=True
     )  



    ORDER_STATUS = (
        ("PLACED", "Placed"),
        ("CONFIRMED", "Confirmed"),
        ("PREPARING", "Preparing"),
        ("OUT_FOR_DELIVERY", "Out for Delivery"),
        ("DELIVERED", "Delivered"),
        ("CANCELLED", "Cancelled"),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="orders"
    )

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE
    )

    # Address Snapshot
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    house_no = models.CharField(max_length=100)
    area = models.CharField(max_length=255)
    landmark = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    delivery_fee = models.DecimalField(max_digits=10, decimal_places=2)
    platform_fee = models.DecimalField(max_digits=10, decimal_places=2)
    gst = models.DecimalField(
    max_digits=10,
    decimal_places=2
)

    discount = models.DecimalField(
    max_digits=10,
    decimal_places=2,
    default=0
)  
 
    total = models.DecimalField(
    max_digits=10,
    decimal_places=2
)  

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHODS,
        default="COD"
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="PENDING"
    )

    order_status = models.CharField(
        max_length=30,
        choices=ORDER_STATUS,
        default="PLACED"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.id}"




class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    item_name = models.CharField(max_length=200)

    item_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    quantity = models.PositiveIntegerField()

    item_image = models.ImageField(
        upload_to="order_items/"
    )

    @property
    def total_price(self):
        return self.item_price * self.quantity

    def __str__(self):
        return self.item_name  