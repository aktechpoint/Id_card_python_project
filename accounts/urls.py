

# from django.urls import path
# from django.contrib.auth import views as auth_views
# from . import views

# urlpatterns = [
#     path('login/', views.login_view, name='login'),
#     path('logout/', views.logout_view, name='logout'),
#     path('forgot-password/', views.forgot_password, name='forgot_password'),
#     path('verify-otp/', views.verify_otp, name='verify_otp'),
#     path('reset-password/', views.reset_password, name='reset_password'),
#     path('create-user/', views.create_user, name='create_user'),
#     path("change_password/", views.change_password, name="change_password"),
#     # Password change
#     # path(
#     #     'password_change/',
#     #     auth_views.PasswordChangeView.as_view(template_name="accounts/password_change.html"),
#     #     name='password_change'
#     # ),
#     # path(
#     #     'password_change/done/',
#     #     auth_views.PasswordChangeDoneView.as_view(template_name="accounts/password_change_done.html"),
#     #     name='password_change_done'
#     # ),

# #     path(
# #     'password_change/',
# #     auth_views.PasswordChangeView.as_view(template_name="accounts/password_change.html"),
# #     name='password_change'
# # ),

# ]


from django.urls import path
from . import views



urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path("register/student/", views.register_student, name="register_student"),    # Password Reset with OTP
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path("resend-otp/", views.resend_otp, name="resend_otp"),
    path('reset-password/', views.reset_password, name='reset_password'),

    # Change password (when logged in)
    path("change-password/", views.change_password, name="change_password"),

    # User creation
    path('create-user/', views.create_user, name='create_user'),
]


   