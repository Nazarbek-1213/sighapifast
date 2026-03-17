import re
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

User = get_user_model()


─────────────────────────────────

class UserChangeSerializer(serializers.ModelSerializer):


    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "phone_number")



    def validate_first_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Ism bo'sh bo'lishi mumkin emas.")
        if len(value) < 2:
            raise serializers.ValidationError("Ism kamida 2 ta belgidan iborat bo'lishi kerak.")
        if len(value) > 50:
            raise serializers.ValidationError("Ism 50 ta belgidan oshmasligi kerak.")
        if not re.match(r"^[a-zA-ZА-Яа-яЎўҚқҒғҲҳ' -]+$", value):
            raise serializers.ValidationError("Ismda faqat harflar, apostrof va tire ishlatilishi mumkin.")
        return value


    def validate_last_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Familiya bo'sh bo'lishi mumkin emas.")
        if len(value) < 2:
            raise serializers.ValidationError("Familiya kamida 2 ta belgidan iborat bo'lishi kerak.")
        if len(value) > 50:
            raise serializers.ValidationError("Familiya 50 ta belgidan oshmasligi kerak.")
        if not re.match(r"^[a-zA-ZА-Яа-яЎўҚқҒғҲҳ' -]+$", value):
            raise serializers.ValidationError("Familiyada faqat harflar, apostrof va tire ishlatilishi mumkin.")
        return value

    def validate_username(self, value: str) -> str:
        value = value.strip().lower()
        if len(value) < 3:
            raise serializers.ValidationError("Username kamida 3 ta belgidan iborat bo'lishi kerak.")
        if len(value) > 30:
            raise serializers.ValidationError("Username 30 ta belgidan oshmasligi kerak.")
        if not re.match(r"^[a-z0-9._-]+$", value):
            raise serializers.ValidationError(
                "Username faqat kichik harflar, raqamlar, nuqta, tire va pastki chiziq dan iborat bo'lishi mumkin."
            )
        if value.startswith((".", "-", "_")) or value.endswith((".", "-", "_")):
            raise serializers.ValidationError("Username maxsus belgi bilan boshlanishi yoki tugashi mumkin emas.")
        # Unique tekshiruv (update paytida o'zini chiqarib tashlash)
        qs = User.objects.filter(username=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Bu username allaqachon band.")
        return value


    def validate_email(self, value: str) -> str:
        value = value.strip().lower()

        from django.core.validators import validate_email as django_validate_email
        try:
            django_validate_email(value)
        except DjangoValidationError:
            raise serializers.ValidationError("Noto'g'ri email manzil.")

        qs = User.objects.filter(email=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Bu email allaqachon ro'yxatdan o'tgan.")
        return value

    def validate_phone_number(self, value: str) -> str:
        value = value.strip()
        if not value:
            return value
        pattern = r"^\+?998\d{9}$"
        if not re.match(pattern, value):
            raise serializers.ValidationError(
                "Telefon raqam noto'g'ri. Namuna: +998901234567"
            )
        qs = User.objects.filter(phone_number=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Bu telefon raqam allaqachon band.")
        return value



class ForgotPasswordSerializer(serializers.Serializer):

    email = serializers.EmailField()

    def validate_email(self, value: str) -> str:
        value = value.strip().lower()
        if not User.objects.filter(email=value).exists():

            raise serializers.ValidationError(
                "Bu email bilan ro'yxatdan o'tgan foydalanuvchi topilmadi."
            )
        return value



class ResetPasswordSerializer(serializers.Serializer):

    token        = serializers.CharField(write_only=True)
    uid          = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, min_length=8)


    def validate_token(self, value: str) -> str:
        if not value.strip():
            raise serializers.ValidationError("Token bo'sh bo'lishi mumkin emas.")
        return value.strip()

    def validate_uid(self, value: str) -> str:
        if not value.strip():
            raise serializers.ValidationError("UID bo'sh bo'lishi mumkin emas.")
        return value.strip()

    def validate_new_password(self, value: str) -> str:
        if len(value) < 8:
            raise serializers.ValidationError("Parol kamida 8 ta belgidan iborat bo'lishi kerak.")
        if not re.search(r"[A-Z]", value):
            raise serializers.ValidationError("Parolda kamida bitta katta harf bo'lishi kerak.")
        if not re.search(r"[a-z]", value):
            raise serializers.ValidationError("Parolda kamida bitta kichik harf bo'lishi kerak.")
        if not re.search(r"\d", value):
            raise serializers.ValidationError("Parolda kamida bitta raqam bo'lishi kerak.")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", value):
            raise serializers.ValidationError("Parolda kamida bitta maxsus belgi bo'lishi kerak (!@#$ ...).")
        try:
            validate_password(value)
        except DjangoValidationError as e:
            raise serializers.ValidationError(list(e.messages))
        return value

    def validate(self, attrs: dict) -> dict:
        if attrs.get("new_password") != attrs.get("confirm_password"):
            raise serializers.ValidationError({"confirm_password": "Parollar bir-biriga mos kelmadi."})

        from django.utils.http import urlsafe_base64_decode
        from django.contrib.auth.tokens import default_token_generator

        try:
            uid  = urlsafe_base64_decode(attrs["uid"]).decode()
            user = User.objects.get(pk=uid)
        except (User.DoesNotExist, ValueError, TypeError, OverflowError):
            raise serializers.ValidationError({"uid": "Noto'g'ri yoki muddati o'tgan havola."})

        if not default_token_generator.check_token(user, attrs["token"]):
            raise serializers.ValidationError({"token": "Token yaroqsiz yoki muddati tugagan."})

        attrs["user"] = user
        return attrs

    def save(self, **kwargs) -> User:
        user: User = self.validated_data["user"]
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password"])
        return user
