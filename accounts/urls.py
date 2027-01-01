
from django.urls import path, include
from . import views
from django.contrib.auth import views as auth_views


urlpatterns = [

    # Home
    path("", views.home, name="home"),

    # Authentication
    path("signin/", views.signin, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # OTP Signup
    path("send-otp/", views.send_otp, name="send_otp"),
    path("verify-otp/", views.verify_otp, name="verify_otp"),

    # Complete Profile
    path(
        "complete-profile/",
        views.complete_profile,
        name="complete_profile"
    ),

    # Login Redirect
    path("after-login/", views.after_login, name="after_login"),

    # Dashboard
    path("dashboard/", views.dashboard, name="dashboard"),

    # Profile
    path("my-profile/", views.my_profile, name="my_profile"),
    path("update_profile/", views.update_profile, name="update_profile"),

    # About
    path("about/", views.about, name="about"),

    # Forgot Password
    path("forgot-password/", views.forgot_password, name="forgot_password"),
    path("verify-reset-otp/", views.verify_reset_otp, name="verify_reset_otp"),
    path("reset-password/", views.reset_password, name="reset_password"),

    # Nutrition App URLs
    path("", include("nutrition.urls")),

]