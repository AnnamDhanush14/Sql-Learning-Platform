from typing import Any
from django.conf import settings
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.authentication.services import UserService
from apps.authentication.serializers import (
    RegisterRequestSerializer,
    LoginRequestSerializer,
    ChangePasswordRequestSerializer,
    ResetPasswordRequestSerializer,
    ResetPasswordConfirmSerializer,
    UserResponseSerializer
)

class BaseAuthView(APIView):
    """Base API view providing utility methods for authentication handlers."""
    
    def get_client_ip(self, request: Request) -> str:
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0].strip()
        else:
            ip = request.META.get("REMOTE_ADDR", "0.0.0.0")
        return ip

    def get_user_agent(self, request: Request) -> str:
        return request.META.get("HTTP_USER_AGENT", "")[:500]

    def set_refresh_cookie(self, response: Response, refresh_token: str) -> None:
        # Standard configuration for secure cookies
        response.set_cookie(
            key="__Host-refresh-token",
            value=refresh_token,
            httponly=True,
            secure=True,
            samesite="Strict",
            path="/",
            max_age=30 * 24 * 60 * 60  # 30 days
        )

    def delete_refresh_cookie(self, response: Response) -> None:
        response.delete_cookie(
            key="__Host-refresh-token",
            path="/"
        )


class RegisterView(BaseAuthView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = RegisterRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Input validation failed.",
                        "details": serializer.errors
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = UserService.register_user(
                username=serializer.validated_data["username"],
                email=serializer.validated_data["email"],
                password=serializer.validated_data["password"]
            )
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": str(e)
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        response_data = UserResponseSerializer(user).data
        return Response(
            {
                "success": True,
                "data": response_data
            },
            status=status.HTTP_201_CREATED
        )


class LoginView(BaseAuthView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = LoginRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Missing required login fields."
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        ip_address = self.get_client_ip(request)
        user_agent = self.get_user_agent(request)

        try:
            user, access, refresh = UserService.authenticate_user(
                username=serializer.validated_data["username"],
                password=serializer.validated_data["password"],
                ip_address=ip_address,
                user_agent=user_agent
            )
        except Exception as e:
            # Matches DRF PermissionDenied or AuthenticationFailed status codes
            status_code = getattr(e, "status_code", status.HTTP_401_UNAUTHORIZED)
            code = "ERR_AUTH_LOCKED" if status_code == 403 else "ERR_AUTH_INVALID_CREDENTIALS"
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": code,
                        "message": str(e)
                    }
                },
                status=status_code
            )

        response = Response({
            "success": True,
            "data": {
                "access_token": access,
                "expires_in": 900,
                "user": UserResponseSerializer(user).data
            }
        })
        self.set_refresh_cookie(response, refresh)
        return response


class RefreshTokenView(BaseAuthView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        # Read from secure HttpOnly cookie
        refresh_token = request.COOKIES.get("__Host-refresh-token")
        if not refresh_token:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_AUTH_INVALID_TOKEN",
                        "message": "Refresh token is missing."
                    }
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        ip_address = self.get_client_ip(request)
        user_agent = self.get_user_agent(request)

        try:
            new_access, new_refresh = UserService.refresh_user_token(
                raw_refresh_token=refresh_token,
                ip_address=ip_address,
                user_agent=user_agent
            )
        except Exception as e:
            response = Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_AUTH_INVALID_TOKEN",
                        "message": str(e)
                    }
                },
                status=status.HTTP_401_UNAUTHORIZED
            )
            # Clear invalid token cookie on failure
            self.delete_refresh_cookie(response)
            return response

        response = Response({
            "success": True,
            "data": {
                "access_token": new_access,
                "expires_in": 900
            }
        })
        self.set_refresh_cookie(response, new_refresh)
        return response


class LogoutView(BaseAuthView):
    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        refresh_token = request.COOKIES.get("__Host-refresh-token")
        if refresh_token:
            UserService.logout_user(refresh_token)

        response = Response({
            "success": True,
            "data": {
                "message": "Logout successful. Session invalidated."
            }
        })
        self.delete_refresh_cookie(response)
        return response


class ChangePasswordView(BaseAuthView):
    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        serializer = ChangePasswordRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Validation failed.",
                        "details": serializer.errors
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            UserService.change_user_password(
                user=request.user,
                old_password=serializer.validated_data["old_password"],
                new_password=serializer.validated_data["new_password"]
            )
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_AUTH_INVALID_CREDENTIALS",
                        "message": str(e)
                    }
                },
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Since all other tokens were revoked, request the client to re-login or clear cookies.
        response = Response({
            "success": True,
            "data": {
                "message": "Password changed successfully. Active sessions terminated."
            }
        })
        self.delete_refresh_cookie(response)
        return response


class ResetPasswordRequestView(BaseAuthView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = ResetPasswordRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Invalid email formatting."
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        ip_address = self.get_client_ip(request)
        
        # Generates the reset token
        raw_token = UserService.create_password_reset_request(
            email=serializer.validated_data["email"],
            ip_address=ip_address
        )
        
        # In a real environment, you would dispatch a background email task here.
        # For our catalog architecture API requirements, we return success.
        return Response({
            "success": True,
            "data": {
                "message": "If the email is registered, password reset instructions have been sent."
            }
        })


class ResetPasswordConfirmView(BaseAuthView):
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        serializer = ResetPasswordConfirmSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": "Validation failed.",
                        "details": serializer.errors
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        ip_address = self.get_client_ip(request)

        try:
            UserService.reset_password_with_token(
                raw_token=str(serializer.validated_data["token"]),
                new_password=serializer.validated_data["new_password"],
                ip_address=ip_address
            )
        except Exception as e:
            return Response(
                {
                    "success": False,
                    "error": {
                        "code": "ERR_VALIDATION_FAILED",
                        "message": str(e)
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response({
            "success": True,
            "data": {
                "message": "Password reset successfully. Active sessions revoked."
            }
        })
