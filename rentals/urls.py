from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (VehicleCategoryViewSet,VehicleViewSet,BookingViewSet,)

router = DefaultRouter()
router.register("categories", VehicleCategoryViewSet)
router.register("vehicles", VehicleViewSet)
router.register("bookings", BookingViewSet, basename="booking")

urlpatterns = [
    path("", include(router.urls)),
]