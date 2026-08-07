from django import forms
from .models import Review
  

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review

        fields = [
            "rating",
            "review",
        ]

        widgets = {
            "rating": forms.Select(
                choices=[
                    (1, "⭐ 1 - Poor"),
                    (2, "⭐⭐ 2 - Fair"),
                    (3, "⭐⭐⭐ 3 - Good"),
                    (4, "⭐⭐⭐⭐ 4 - Very Good"),
                    (5, "⭐⭐⭐⭐⭐ 5 - Excellent"),
                ],
                attrs={
                    "class": "form-select",
                },
            ),

            "review": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Share your experience...",
                }
            ),
        }