from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, UserLogin, PasswordResetOTP


# --------------------
# Custom User Admin
# --------------------
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ("id", "email", "username", "is_superadmin", "is_school_admin", "is_staff_member", "is_active")
    list_filter = ("is_superadmin", "is_school_admin", "is_staff_member", "is_active")
    search_fields = ("email", "username")
    ordering = ("id",)

    fieldsets = (
        (None, {"fields": ("username", "email", "password")}),
        ("Roles", {"fields": ("is_superadmin", "is_school_admin", "is_staff_member")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "password1", "password2", "is_superadmin", "is_school_admin", "is_staff_member", "is_active"),
        }),
    )


# --------------------
# User Login Admin
# --------------------
@admin.register(UserLogin)
class UserLoginAdmin(admin.ModelAdmin):
    list_display = ("user", "ip_address", "device_info", "login_time", "logout_time", "successful")
    list_filter = ("successful", "login_time")
    search_fields = ("user__email", "ip_address", "device_info")


# --------------------
# OTP Admin
# --------------------
@admin.register(PasswordResetOTP)
class PasswordResetOTPAdmin(admin.ModelAdmin):
    list_display = ("user", "otp", "created_at", "is_used")
    list_filter = ("is_used", "created_at")
    search_fields = ("user__email", "otp")


# Register Custom User
admin.site.register(CustomUser, CustomUserAdmin)
