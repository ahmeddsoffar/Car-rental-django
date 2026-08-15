from rest_framework import generics
from rest_framework.permissions import AllowAny
from rest_framework.throttling import ScopedRateThrottle

from .serializers import RegisterSerializer


class RegisterView(generics.CreateAPIView):  ## anyone can sign up, then hit /api/auth/token/
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny] 

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"