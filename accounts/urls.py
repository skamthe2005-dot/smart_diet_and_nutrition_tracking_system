from django.contrib import admin
from django.urls import path,include
from . import views
from django.contrib.auth import views as auth_views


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
     path(
        'update_profile/',
        views.update_profile,
        name='update_profile'
    ),
     path(
        'my-profile/',
        views.my_profile,
        name='my_profile'
    ),
    path(
        'logout/',
        auth_views.LogoutView.as_view(
            next_page='login'
        ),
        name='logout'
    ),
    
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

path(
    'forgot-password/',
    views.forgot_password,
    name='forgot_password'
),

path(
    'verify-reset-otp/',
    views.verify_reset_otp,
    name='verify_reset_otp'
),

path(
    'reset-password/',
    views.reset_password,
    name='reset_password'
),
path('forgot-password/', views.forgot_password, name='forgot_password'),

path('verify-reset-otp/', views.verify_reset_otp, name='verify_reset_otp'),

path('reset-password/', views.reset_password, name='reset_password'),
]