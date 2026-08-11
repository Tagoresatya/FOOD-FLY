from django.db import models

class Coupon(models.Model):

    code = models.CharField(max_length=20, unique=True)

    discount_type = models.CharField(
        max_length=10,
        choices=(
            ("PERCENT", "Percentage"),
            ("FLAT", "Flat Amount"),
        ),
        default="PERCENT"
    )

    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    minimum_order_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    max_discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    active = models.BooleanField(default=True)

    valid_from = models.DateTimeField()

    valid_until = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.code
