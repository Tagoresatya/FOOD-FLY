from django.db import models
from django.contrib.auth.models import User


class Address(models.Model):

    ADDRESS_TYPES = (
    ("Home", "Home"),
    ("Work", "Work"),
    ("Other", "Other"),
    )


    address_type = models.CharField(
        max_length=10,
        choices=ADDRESS_TYPES,
        default="Home"
    )
     

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="addresses"
    )

    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)

    house_no = models.CharField(max_length=100)
    area = models.CharField(max_length=255)
    landmark = models.CharField(max_length=255, blank=True)

    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)

    is_default = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_default", "-created_at"]

    def __str__(self):
        return f"{self.full_name} - {self.city}"