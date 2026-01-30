from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from datetime import timedelta
import random, string


# --------------------
# Custom User Model
# --------------------
# class CustomUser(AbstractUser):
#     is_superadmin = models.BooleanField(default=False)  # Only superadmin can create users
#     is_school_admin = models.BooleanField(default=False)
#     is_staff_member = models.BooleanField(default=False)

#     email = models.EmailField(unique=True)

#     USERNAME_FIELD = "email"   # login with email
#     REQUIRED_FIELDS = ["username"]  # username still required internally

#     def __str__(self):
#         return f"{self.email} ({'Superadmin' if self.is_superadmin else 'School Admin' if self.is_school_admin else 'Staff'})"

class CustomUser(AbstractUser):
    is_superadmin = models.BooleanField(default=False)  # Only superadmin can create users
    is_school_admin = models.BooleanField(default=False)
    is_staff_member = models.BooleanField(default=False)
    is_student = models.BooleanField(default=False)  # New role

    email = models.EmailField(unique=True)

    USERNAME_FIELD = "email"   # login with email
    REQUIRED_FIELDS = ["username"]  # username still required internally

    def __str__(self):
        if self.is_superadmin:
            role = "Superadmin"
        elif self.is_school_admin:
            role = "School Admin"
        elif self.is_staff_member:
            role = "Staff"
        elif self.is_student:
            role = "Student"
        else:
            role = "User"
        return f"{self.email} ({role})"
# --------------------
# Track User Logins
# --------------------
class UserLogin(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="logins")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    device_info = models.CharField(max_length=255, blank=True, null=True)
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    successful = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.email} - {self.login_time.strftime('%Y-%m-%d %H:%M')}"


# --------------------
# OTP for Password Reset
# --------------------
class PasswordResetOTP(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="reset_otps")
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        return (timezone.now() - self.created_at) < timedelta(minutes=10) and not self.is_used

    @staticmethod
    def generate_otp():
        return ''.join(random.choices(string.digits, k=6))

    def __str__(self):
        return f"OTP for {self.user.email} - {self.otp}"

