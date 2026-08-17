from django.urls import path

from .views import (ForgotPasswordView,VerifyResetCodeView,)

urlpatterns = [
    path("forgot-password/",ForgotPasswordView.as_view()),
    path("reset-password/",VerifyResetCodeView.as_view()),
]