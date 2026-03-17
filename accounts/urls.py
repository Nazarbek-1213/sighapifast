from django.urls import path
from .views import UserChangeView, ForgotPasswordView, ResetPasswordView

urlpatterns = [
    path("me/",               UserChangeView.as_view(),    name="user-change"),
    path("forgot-password/",  ForgotPasswordView.as_view(), name="forgot-password"),
    path("reset-password/",   ResetPasswordView.as_view(),  name="reset-password"),
]
