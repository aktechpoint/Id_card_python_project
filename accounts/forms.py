from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser
from students.models import Student


class StudentRegistrationForm(UserCreationForm):
    name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    roll_no = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    class_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    section = forms.CharField(
        max_length=10,
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    father_name = forms.CharField(
        max_length=255, required=False,
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    image = forms.ImageField(required=False)
    issue_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    valid_till = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    mobile_no = forms.CharField(
        max_length=20, required=False,
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )
    address = forms.CharField(
        widget=forms.Textarea(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"}), 
        required=False
    )
    bloodGroutp = forms.CharField(
        max_length=5, required=False,
        widget=forms.TextInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"})
    )

    class Meta:
        model = CustomUser
        fields = ("username", "email", "password1", "password2")
        widgets = {
            "username": forms.TextInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"}),
            "email": forms.EmailInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"}),
            "password1": forms.PasswordInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"}),
            "password2": forms.PasswordInput(attrs={"class": "w-full border rounded-lg px-3 py-2 mt-1 focus:ring focus:ring-blue-300"}),
        }
