
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.core.mail import send_mail
from .models import CustomUser, PasswordResetOTP

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User

from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required

def login_view(request):
    # If already logged in, skip login page
    if request.user.is_authenticated:
        return redirect("students:dashboard")

    if request.method == "POST":
        username = request.POST.get("username")   # instead of email
        password = request.POST.get("password")
        next_url = request.POST.get("next") or request.GET.get("next")

        from django.contrib.auth import authenticate, login
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if next_url:
                return redirect(next_url)
            return redirect("students:dashboard")
        else:
            messages.error(request, "Invalid username or password")
    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")

# def create_user(request):
#     if not request.user.is_superadmin:
#         return redirect("login")

#     if request.method == "POST":
#         email = request.POST["email"]
#         password = request.POST["password"]
#         role = request.POST["role"]

#         user = CustomUser.objects.create_user(email=email, password=password)
#         if role == "school_admin":
#             user.is_school_admin = True
#         elif role == "staff":
#             user.is_staff_member = True
#         user.save()
#         messages.success(request, "User created successfully")
#         return redirect("dashboard")

#     return render(request, "accounts/register.html")


# def create_user(request):
#     if not request.user.is_superuser:  # <-- changed from is_superadmin
#         return redirect("login")

#     if request.method == "POST":
#         email = request.POST.get("email")
#         password = request.POST.get("password")
#         role = request.POST.get("role")

#         user = CustomUser.objects.create_user(email=email, password=password)

#         if role == "school_admin":
#             user.is_school_admin = True
#         elif role == "staff":
#             user.is_staff_member = True

#         user.save()
#         messages.success(request, "User created successfully")
#         return redirect("dashboard")

#     return render(request, "accounts/register.html")


from django.db import IntegrityError

def create_user(request):
    if not request.user.is_superadmin:  # only superadmin can create users
        return redirect("login")

    if request.method == "POST":
        email = request.POST.get("email")
        username = request.POST.get("username")
        password = request.POST.get("password")
        role = request.POST.get("role")

        # check required fields
        if not email or not password or not role:
            messages.error(request, "All fields are required")
            return redirect("create_user")

        # check duplicate email
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "A user with this email already exists.")
            return redirect("create_user")

        try:
            # create user
            user = CustomUser.objects.create_user(
                email=email,
                username=username,
                password=password
            )

            # assign role
            if role == "school_admin":
                user.is_school_admin = True
            elif role == "staff":
                user.is_staff_member = True
            elif role == "superadmin":
                user.is_superadmin = True

            user.save()
            messages.success(request, "User created successfully")
            return redirect("students:dashboard")

        except IntegrityError:
            messages.error(request, "Error: Could not create user. Please try again.")
            return redirect("create_user")

    return render(request, "accounts/register.html")




from django.shortcuts import render, redirect
from .forms import StudentRegistrationForm
from .models import CustomUser
from students.models import Student

def register_student(request):
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            # Create the user
            user = CustomUser.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password1'],
                is_student=True
            )

            Student.objects.create(
                user=user,  # link to user
                name=form.cleaned_data['name'],
                roll_no=form.cleaned_data['roll_no'],
                class_name=form.cleaned_data['class_name'],
                section=form.cleaned_data['section'],
                father_name=form.cleaned_data['father_name'],
                image=form.cleaned_data['image'],
                issue_date=form.cleaned_data['issue_date'],
                valid_till=form.cleaned_data['valid_till'],
                mobile_no=form.cleaned_data['mobile_no'],
                email=form.cleaned_data['email'],
                address=form.cleaned_data['address'],
                bloodGroutp=form.cleaned_data['bloodGroutp']
            )
            return redirect('login')  # redirect to login after registration
    else:
        form = StudentRegistrationForm()

    return render(request, 'accounts/register_student.html', {'form': form})


# def forgot_password(request):
#     if request.method == "POST":
#         email = request.POST["email"]
#         try:
#             user = CustomUser.objects.get(email=email)
#             otp_code = PasswordResetOTP.generate_otp()
#             PasswordResetOTP.objects.create(user=user, otp=otp_code)
            
#             send_mail(
#                 "Password Reset OTP",
#                 f"Your OTP is: {otp_code}",
#                 "your-email@gmail.com",
#                 [user.email],
#             )
#             request.session["reset_user"] = user.id
#             return redirect("verify_otp")
#         except CustomUser.DoesNotExist:
#             messages.error(request, "No account found with this email")
#     return render(request, "accounts/forgot_password.html")

# def forgot_password(request):
#     if request.method == "POST":
#         email = request.POST.get("email")
#         try:
#             user = CustomUser.objects.get(email=email)

#             # Remove old OTPs
#             PasswordResetOTP.objects.filter(user=user).delete()

#             # Generate new OTP
#             otp_code = PasswordResetOTP.generate_otp()
#             PasswordResetOTP.objects.create(user=user, otp=otp_code)

#             try:
#                 send_mail(
#                     "Password Reset OTP",
#                     f"Your OTP is: {otp_code}",
#                     settings.EMAIL_HOST_USER,
#                     [user.email],
#                 )
#             except Exception:
#                 messages.error(request, "Error sending email. Try again later.")
#                 return redirect("forgot_password")

#             request.session["reset_user"] = user.id
#             messages.success(request, "If an account with this email exists, an OTP has been sent.")
#             return redirect("verify_otp")

#         except CustomUser.DoesNotExist:
#             # Show generic message (better security)
#             messages.success(request, "If an account with this email exists, an OTP has been sent.")
#             return redirect("forgot_password")

#     return render(request, "accounts/forgot_password.html")

# def verify_otp(request):
#     if request.method == "POST":
#         otp_entered = request.POST["otp"]
#         user_id = request.session.get("reset_user")
#         user = CustomUser.objects.get(id=user_id)
#         otp_obj = PasswordResetOTP.objects.filter(user=user, otp=otp_entered, is_used=False).last()
#         if otp_obj and otp_obj.is_valid():
#             otp_obj.is_used = True
#             otp_obj.save()
#             request.session["reset_allowed"] = True
#             return redirect("reset_password")
#         else:
#             messages.error(request, "Invalid or expired OTP")
#     return render(request, "accounts/verify_otp.html")

# def reset_password(request):
#     if request.method == "POST":
#         if not request.session.get("reset_allowed"):
#             return redirect("forgot_password")
#         new_pass = request.POST["password"]
#         user_id = request.session.get("reset_user")
#         user = CustomUser.objects.get(id=user_id)
#         user.set_password(new_pass)
#         user.save()
#         messages.success(request, "Password reset successful")
#         return redirect("login")
#     return render(request, "accounts/reset_password.html")


# accounts/views.py


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from .models import CustomUser, PasswordResetOTP


# Step 1: Forgot Password - Generate & Send OTP
# def forgot_password(request):
#     if request.method == "POST":
#         email = request.POST.get("email")
#         try:
#             user = CustomUser.objects.get(email=email)
#             otp = PasswordResetOTP.generate_otp()
#             PasswordResetOTP.objects.create(user=user, otp=otp, created_at=timezone.now())

#             # Render OTP email template
#             html_message = render_to_string(
#                 "accounts/otp_mail.html",
#                 {"user": user, "otp": otp}
#             )

#             # Send OTP Email
#             email_message = EmailMessage(
#                 subject="Your OTP for Password Reset",
#                 body=html_message,
#                 from_email="noreply@mysite.com",
#                 to=[user.email]
#             )
#             email_message.content_subtype = "html"
#             email_message.send()

#             request.session["reset_user_id"] = user.id
#             messages.success(request, "OTP sent to your email.")
#             return redirect("verify_otp")

#         except CustomUser.DoesNotExist:
#             messages.error(request, "No user found with this email.")
#     return render(request, "accounts/forgot_password.html")


# # Step 2: Verify OTP
# def verify_otp(request):
#     if request.method == "POST":
#         otp = request.POST.get("otp")
#         user_id = request.session.get("reset_user_id")
#         user = get_object_or_404(CustomUser, id=user_id)

#         otp_obj = PasswordResetOTP.objects.filter(user=user, otp=otp, is_used=False).last()
#         if otp_obj and otp_obj.is_valid():
#             otp_obj.is_used = True
#             otp_obj.save()
#             request.session["verified_user_id"] = user.id
#             return redirect("reset_password")
#         else:
#             messages.error(request, "Invalid or expired OTP.")
#     return render(request, "accounts/verify_otp.html")


# # Step 2.1: Resend OTP
# def resend_otp(request):
#     user_id = request.session.get("reset_user_id")
#     if not user_id:
#         messages.error(request, "Session expired. Please try again.")
#         return redirect("forgot_password")

#     user = get_object_or_404(CustomUser, id=user_id)

#     # Generate new OTP
#     otp = PasswordResetOTP.generate_otp()
#     PasswordResetOTP.objects.create(
#         user=user,
#         otp=otp,
#         created_at=timezone.now()
#     )

#     # Render OTP email template
#     html_message = render_to_string(
#         "accounts/otp_mail.html",
#         {"user": user, "otp": otp}
#     )

#     # Send OTP Email
#     email_message = EmailMessage(
#         subject="Your New OTP Code",
#         body=html_message,
#         from_email="noreply@mysite.com",
#         to=[user.email]
#     )
#     email_message.content_subtype = "html"
#     email_message.send()

#     messages.success(request, "A new OTP has been sent to your email.")
#     return redirect("verify_otp")


# # Step 3: Reset Password
# def reset_password(request):
#     if request.method == "POST":
#         password = request.POST.get("password")
#         confirm_password = request.POST.get("confirm_password")
#         if password == confirm_password:
#             user_id = request.session.get("verified_user_id")
#             user = get_object_or_404(CustomUser, id=user_id)
#             user.password = make_password(password)
#             user.save()
#             messages.success(request, "Password reset successful. Please login.")
#             return redirect("login")
#         else:
#             messages.error(request, "Passwords do not match.")
#     return render(request, "accounts/reset_password.html")



from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils import timezone
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from django.conf import settings
from django.contrib.auth.hashers import make_password

from .models import CustomUser, PasswordResetOTP


# Step 1: Forgot Password
def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")
        try:
            user = CustomUser.objects.get(email=email)
            otp = PasswordResetOTP.generate_otp()
            PasswordResetOTP.objects.create(user=user, otp=otp, created_at=timezone.now())

            # Render OTP email template
            html_message = render_to_string(
                "accounts/otp_mail.html",
                {"user": user, "otp": otp}
            )

            # Send OTP Email (Zoho requires authenticated sender)
            email_message = EmailMessage(
                subject="Your OTP for Password Reset",
                body=html_message,
                from_email=settings.EMAIL_HOST_USER,   # FIXED
                to=[user.email]
            )
            email_message.content_subtype = "html"
            email_message.send()

            request.session["reset_user_id"] = user.id
            messages.success(request, "OTP sent to your email.")
            return redirect("verify_otp")

        except CustomUser.DoesNotExist:
            messages.error(request, "No user found with this email.")
    return render(request, "accounts/forgot_password.html")


# Step 2: Verify OTP
def verify_otp(request):
    if request.method == "POST":
        otp = request.POST.get("otp")
        user_id = request.session.get("reset_user_id")
        user = get_object_or_404(CustomUser, id=user_id)

        otp_obj = PasswordResetOTP.objects.filter(user=user, otp=otp, is_used=False).last()
        if otp_obj and otp_obj.is_valid():
            otp_obj.is_used = True
            otp_obj.save()
            request.session["verified_user_id"] = user.id
            return redirect("reset_password")
        else:
            messages.error(request, "Invalid or expired OTP.")
    return render(request, "accounts/verify_otp.html")


# Step 2.1: Resend OTP
def resend_otp(request):
    user_id = request.session.get("reset_user_id")
    if not user_id:
        messages.error(request, "Session expired. Please try again.")
        return redirect("forgot_password")

    user = get_object_or_404(CustomUser, id=user_id)

    # Generate new OTP
    otp = PasswordResetOTP.generate_otp()
    PasswordResetOTP.objects.create(
        user=user,
        otp=otp,
        created_at=timezone.now()
    )

    # Render OTP email template
    html_message = render_to_string(
        "accounts/otp_mail.html",
        {"user": user, "otp": otp}
    )

    # Send OTP Email (Zoho requires authenticated sender)
    email_message = EmailMessage(
        subject="Your New OTP Code",
        body=html_message,
        from_email=settings.EMAIL_HOST_USER,   # FIXED
        to=[user.email]
    )
    email_message.content_subtype = "html"
    email_message.send()

    messages.success(request, "A new OTP has been sent to your email.")
    return redirect("verify_otp")


# Step 3: Reset Password
def reset_password(request):
    if request.method == "POST":
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        if password == confirm_password:
            user_id = request.session.get("verified_user_id")
            user = get_object_or_404(CustomUser, id=user_id)
            user.password = make_password(password)
            user.save()
            messages.success(request, "Password reset successful. Please login.")
            return redirect("login")
        else:
            messages.error(request, "Passwords do not match.")
    return render(request, "accounts/reset_password.html")

# Step 1: Request password reset
# def forgot_password(request):
#     if request.method == "POST":
#         email = request.POST.get("email")
#         try:
#             user = CustomUser.objects.get(email=email)
#             otp = PasswordResetOTP.generate_otp()
#             PasswordResetOTP.objects.create(user=user, otp=otp)

#             # Send OTP via email
#             send_mail(
#                 "Your OTP for Password Reset",
#                 f"Hello, your OTP is {otp}. It is valid for 10 minutes.",
#                 "noreply@mysite.com",
#                 [user.email],
#             )

#             request.session["reset_user_id"] = user.id
#             messages.success(request, "OTP sent to your email.")
#             return redirect("verify_otp")
#         except CustomUser.DoesNotExist:
#             messages.error(request, "No user found with this email.")
#     return render(request, "accounts/forgot_password.html")


# # Step 2: Verify OTP
# def verify_otp(request):
#     if request.method == "POST":
#         otp = request.POST.get("otp")
#         user_id = request.session.get("reset_user_id")
#         user = get_object_or_404(CustomUser, id=user_id)

#         otp_obj = PasswordResetOTP.objects.filter(user=user, otp=otp, is_used=False).last()
#         if otp_obj and otp_obj.is_valid():
#             otp_obj.is_used = True
#             otp_obj.save()
#             request.session["verified_user_id"] = user.id
#             return redirect("reset_password")
#         else:
#             messages.error(request, "Invalid or expired OTP.")
#     return render(request, "accounts/verify_otp.html")

#     from django.utils import timezone
# import random

# def resend_otp(request):
#     user_id = request.session.get("reset_user_id")
#     if not user_id:
#         messages.error(request, "Session expired. Please try again.")
#         return redirect("forgot_password")

#     user = get_object_or_404(CustomUser, id=user_id)

#     # Generate new OTP
#     otp = PasswordResetOTP.generate_otp()

#     # Save/update OTP in DB
#     PasswordResetOTP.objects.create(
#         user=user,
#         otp=otp,
#         created_at=timezone.now()
#     )

#     # Send OTP email
#     send_mail(
#         "Your New OTP Code",
#         f"Your OTP code is {otp}. It is valid for 10 minutes.",
#         "noreply@example.com",
#         [user.email],
#     )

#     messages.success(request, "A new OTP has been sent to your email.")
#     return redirect("verify_otp")


# # Step 3: Reset password
# def reset_password(request):
#     if request.method == "POST":
#         password = request.POST.get("password")
#         confirm_password = request.POST.get("confirm_password")
#         if password == confirm_password:
#             user_id = request.session.get("verified_user_id")
#             user = get_object_or_404(CustomUser, id=user_id)
#             user.password = make_password(password)
#             user.save()
#             messages.success(request, "Password reset successful. Please login.")
#             return redirect("login")
#         else:
#             messages.error(request, "Passwords do not match.")
#     return render(request, "accounts/reset_password.html")

# @login_required
# def change_password(request):
#     if request.method == "POST":
#         old_password = request.POST.get("old_password")
#         new_password = request.POST.get("new_password")
#         confirm_password = request.POST.get("confirm_password")

#         if not request.user.check_password(old_password):
#             messages.error(request, "Old password is incorrect.")
#             return redirect("change_password")

#         if new_password != confirm_password:
#             messages.error(request, "New passwords do not match.")
#             return redirect("change_password")

#         request.user.set_password(new_password)
#         request.user.save()
#         messages.success(request, "Password changed successfully. Please log in again.")
#         return redirect("login")

#     return render(request, "accounts/change_password.html")








@login_required
def change_password(request):
    if request.method == "POST":
        old_password = request.POST.get("old_password")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        # Check old password
        if not request.user.check_password(old_password):
            messages.error(request, "Old password is incorrect.")
            return redirect("change_password")

        # Check new password match
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return redirect("change_password")

        # Update password
        request.user.set_password(new_password)
        request.user.save()

        # Keep user logged in after password change
        update_session_auth_hash(request, request.user)

        messages.success(request, "Password changed successfully!")
        return redirect("login")  # redirect wherever you want after success

    return render(request, "accounts/change_password.html")

