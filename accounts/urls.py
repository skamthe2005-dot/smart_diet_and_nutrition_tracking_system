from django.contrib import admin
from django.urls import path,include
from . import views


urlpatterns = [
    path('',views.home,name="home"),
    path('signin/',views.signin,name="signup"),
    path('login/',views.login_view,name="login"),
   
    path(
        "email-otp/verify/",
        views.verify_email_otp,
        name="verify_email_otp",
    ),
    path('dashboard/',views.dashboard,name="dashboard"),
    path('about/',views.about,name="about"),
    path('update_profile/',views.update_profile,name="update_profile"),
    path('',include('nutrition.urls')),
    path(
    'complete-profile/',
    views.complete_profile,
    name='complete_profile'
),
    path("after-login/", views.after_login, name="after_login"),
    path("forgot_password/", views.forgot_password, name='forgot_password'),
    path('logout/', views.logout_view, name='logout'),
    path('send-otp/', views.send_otp, name='send_otp'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path(
    'complete-signup/',
    views.complete_signup,
    name='complete_signup'
),
]