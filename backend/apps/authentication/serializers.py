import re
from rest_framework import serializers
from apps.authentication.models import User

class RegisterRequestSerializer(serializers.Serializer):
    """Validates user signup details."""
    username = serializers.CharField(max_length=50)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate_username(self, value: str) -> str:
        if not re.match(r'^[a-zA-Z0-9_]{3,50}$', value):
            raise serializers.ValidationError(
                "Username must be 3-50 characters and contain only letters, numbers, and underscores."
            )
        return value

    def validate_password(self, value: str) -> str:
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        if not any(c.isupper() for c in value):
            raise serializers.ValidationError("Password must contain at least one uppercase letter.")
        if not any(c.islower() for c in value):
            raise serializers.ValidationError("Password must contain at least one lowercase letter.")
        if not any(c.isdigit() for c in value):
            raise serializers.ValidationError("Password must contain at least one digit.")
        if not any(c in "!@#$%^&*()_+-=[]{}|;':\",./<>?" for c in value):
            raise serializers.ValidationError("Password must contain at least one special character.")
        return value


class LoginRequestSerializer(serializers.Serializer):
    """Validates login credentials."""
    username = serializers.CharField(max_length=254)
    password = serializers.CharField(write_only=True)


class ChangePasswordRequestSerializer(serializers.Serializer):
    """Validates password update request."""
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_new_password(self, value: str) -> str:
        # Re-use password strength logic
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        if not any(c.isupper() for c in value):
            raise serializers.ValidationError("Password must contain at least one uppercase letter.")
        if not any(c.islower() for c in value):
            raise serializers.ValidationError("Password must contain at least one lowercase letter.")
        if not any(c.isdigit() for c in value):
            raise serializers.ValidationError("Password must contain at least one digit.")
        return value


class ResetPasswordRequestSerializer(serializers.Serializer):
    """Validates password reset request emails."""
    email = serializers.EmailField()


class ResetPasswordConfirmSerializer(serializers.Serializer):
    """Validates password override token and payload."""
    token = serializers.UUIDField(format='hex_verbose')
    new_password = serializers.CharField(write_only=True)

    def validate_new_password(self, value: str) -> str:
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        return value


class UserResponseSerializer(serializers.ModelSerializer):
    """Formats output payloads for User models."""
    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "display_name",
            "is_email_verified",
            "date_joined"
        ]
        read_only_fields = fields
