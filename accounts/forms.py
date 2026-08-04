from django import forms
from .models import Address


class AddressForm(forms.ModelForm):

    class Meta:
        model = Address

        fields = [
            "address_type",
            "full_name",
            "phone",
            "house_no",
            "area",
            "landmark",
            "city",
            "state",
            "pincode",
            "is_default",
        ]

        widgets = {
            "address_type": forms.Select(attrs={
        "class": "form-control"
        }),

            "full_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Full Name"
            }),

            "phone": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Phone Number"
            }),

            "house_no": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Flat / House No."
            }),

            "area": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Area / Street"
            }),

            "landmark": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Landmark (Optional)"
            }),

            "city": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "City"
            }),

            "state": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "State"
            }),

            "pincode": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Pincode"
            }),

            "is_default": forms.CheckboxInput(attrs={
                "class": "form-check-input"
            }),
        }