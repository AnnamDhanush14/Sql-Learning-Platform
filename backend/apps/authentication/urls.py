from django.urls import path
from apps.authentication.views import (
    RegisterView,
    LoginView,
    RefreshTokenView,
    LogoutView,
    ChangePasswordView,
    ResetPasswordRequestView,
    ResetPasswordConfirmView
)

app_name = "authentication"

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("token/refresh/", RefreshTokenView.as_view(), name="token_refresh"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password/change/", ChangePasswordView.as_view(), name="password_change"),
    path("password/reset-request/", ResetPasswordRequestView.as_view(), name="password_reset_request"),
    path("password/reset-confirm/", ResetPasswordConfirmView.as_view(), name="password_reset_confirm"),
]
