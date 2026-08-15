from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from .filters import VehicleFilter
from .models import VehicleCategory, Vehicle, Booking
from .permission import IsAdminOrReadOnly, IsOwnerOrAdmin
from .serializers import (VehicleCategorySerializer,VehicleSerializer,BookingSerializer,)


class VehicleCategoryViewSet(viewsets.ModelViewSet):
    queryset = VehicleCategory.objects.all()
    serializer_class = VehicleCategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ['name']


class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.select_related('vehicle_category')
    serializer_class = VehicleSerializer
    permission_classes = [IsAdminOrReadOnly]

    filterset_class = VehicleFilter
    search_fields = ['brand', 'model']
    ordering_fields = ['daily_rate', 'mileage']

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def maintenance(self, request, pk=None):  ## staff toggles the car in/out of service
        vehicle = self.get_object()

        if vehicle.maintenance_status == Vehicle.Maintenance.IN_MAINTENANCE:
            vehicle.maintenance_status = Vehicle.Maintenance.AVAILABLE
        else:
            vehicle.maintenance_status = Vehicle.Maintenance.IN_MAINTENANCE

        vehicle.save()

        return Response(VehicleSerializer(vehicle).data,status=status.HTTP_200_OK)


class BookingViewSet(viewsets.ModelViewSet):

    serializer_class = BookingSerializer

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "bookings"

    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):  ## what data can the user see
        if self.request.user.is_staff:
            return Booking.objects.all()
        return Booking.objects.filter(user=self.request.user)

    @transaction.atomic  ## covers  the creation with selecforupdate
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    ## serlizer here do 3 steps 
    # serializer = self.get_serializer(data=request.data) ## get the orginal data and the bookingSerializer class
    # serializer.is_valid(raise_exception=True) ## validate the data so now we can say serializer.validated_data
    # self.perform_create(serializer)
    def perform_create(self, serializer):  
        start = serializer.validated_data["start_date"]
        end = serializer.validated_data["end_date"]
        vehicle = serializer.validated_data["vehicle"]  ## already locked

        days = (end - start).days

        serializer.save(user=self.request.user,total_cost=days * vehicle.daily_rate,)

    @action(detail=True, methods=["post"])  ## user cancels their own booking
    def cancel(self, request, pk=None):
        booking = self.get_object()

        if booking.status != Booking.Status.PENDING:
            raise ValidationError("Only pending bookings can be cancelled.")

        booking.status = Booking.Status.CANCELLED
        booking.save()

        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def complete(self, request, pk=None):  ## staff marks the rental finished
        booking = self.get_object()

        if booking.status == Booking.Status.CONFIRMED:
            raise ValidationError("This booking is already completed.")

        booking.status = Booking.Status.CONFIRMED
        booking.save()

        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_200_OK
        )