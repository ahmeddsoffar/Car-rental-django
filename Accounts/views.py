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

class ForgotPasswordView(generics.GenericAPIView):  ## here using genericAPIView as here is a custom post logic only
    serializer_class = ForgotPasswordSerializer
    permission_classes = [AllowAny]

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    @extend_schema(responses={200: OpenApiResponse(description="Code sent if the email is registered.")}) ## for swagger
    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]

        user = User.objects.filter(email=email).first()
        if user is not None:
            ## keep the rows (admin can audit them), just mark the old ones unusable
            PasswordResetCode.objects.filter(user=user, is_valid=True).update(is_valid=False)
            code = str(random.randint(100000, 999999))
            PasswordResetCode.objects.create(user=user,code=code)
            print(f"Reset code: {code} (valid for 1 minute)")
            print("after the min expires, hit forgot password again to get a new code.")

        return Response({"message": "Code sent."},status=status.HTTP_200_OK) ## will always sent msg sent so attacker 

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

        reset_code = PasswordResetCode.objects.filter(user__email=email,code=code,is_valid=True).first()
        if reset_code is None:
            return Response({"detail": "Invalid or expired code."},status=status.HTTP_400_BAD_REQUEST)

        if reset_code.is_expired():
            reset_code.invalidate()
            print("Code expired, hit forgot password again to get a new code.")
            return Response({"detail": "Code expired, hit forgot password again."},status=status.HTTP_400_BAD_REQUEST)

        user = reset_code.user
        user.set_password(password)
        user.save()
        ## burn every outstanding code for this user, but keep the rows for the admin trail
        PasswordResetCode.objects.filter(user=user, is_valid=True).update(is_valid=False)
        return Response({"message": "Password updated."})
