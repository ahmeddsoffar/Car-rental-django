from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.throttling import ScopedRateThrottle
from drf_spectacular.utils import extend_schema, OpenApiResponse

from Accounts.models import PasswordResetCode

from .serializers import RegisterSerializer , ForgotPasswordSerializer, VerifyResetCodeSerializer
from rest_framework.response import Response
from rest_framework import status
import random
from django.contrib.auth.models import User

class RegisterView(generics.CreateAPIView):  ## anyone can sign up, then hit /api/auth/token/
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

class ForgotPasswordView(generics.GenericAPIView):
    serializer_class = ForgotPasswordSerializer
    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    @extend_schema(responses={200: OpenApiResponse(description="Code sent if the email is registered.")})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        ## same response either way, so the endpoint can't be used to probe for registered emails
        user = User.objects.filter(email=email).first()
        if user is not None:
            code = str(random.randint(100000, 999999))
            PasswordResetCode.objects.create(user=user,code=code)
            print(f"Reset code: {code}")

        return Response({"message": "Code sent."},status=status.HTTP_200_OK)

class VerifyResetCodeView(generics.GenericAPIView):
    serializer_class = VerifyResetCodeSerializer
    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    @extend_schema(responses={200: OpenApiResponse(description="Password updated.")})
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        code = serializer.validated_data["code"]
        password = serializer.validated_data["new_password"]

        reset_code = PasswordResetCode.objects.filter(user__email=email,code=code).first()
        if reset_code is None:
            return Response({"detail": "Invalid or expired code."},status=status.HTTP_400_BAD_REQUEST)

        user = reset_code.user
        user.set_password(password)
        user.save()
        PasswordResetCode.objects.filter(user=user).delete()  ## burn every outstanding code for this user
        return Response({"message": "Password updated."})
