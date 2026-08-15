from django.utils import timezone
from rest_framework import serializers

from .models import VehicleCategory, Vehicle, Booking, Payment


class VehicleCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleCategory
        fields = ['id', 'name', 'description', 'slug']
        read_only_fields = ['slug']


class VehicleSerializer(serializers.ModelSerializer):
    category = VehicleCategorySerializer(source='vehicle_category', read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=VehicleCategory.objects.all(),source='vehicle_category',write_only=True,)

    class Meta:
        model = Vehicle
        fields = [
            'id', 'category', 'category_id', 'brand', 'model', 'daily_rate',
            'transmission_type', 'fuel_type', 'mileage',
            'maintenance_status', 'is_active',
        ]

    def validate_daily_rate(self, value):
        if value <= 0:
            raise serializers.ValidationError("Daily rate must be greater than zero.")
        return value


class BookingSerializer(serializers.ModelSerializer):
    vehicle = VehicleSerializer(read_only=True)

    vehicle_id = serializers.PrimaryKeyRelatedField(queryset=Vehicle.objects.all(),source='vehicle',write_only=True)

    user = serializers.StringRelatedField(read_only=True) ## to see the username of the user who made the booking

    class Meta:
        model = Booking
        fields = ['id','user','vehicle','vehicle_id','start_date','end_date','total_cost','status','created_at',]

        read_only_fields = ['user','total_cost','status','created_at',]



    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        vehicle = data.get('vehicle')

        if start_date >= end_date:
            raise serializers.ValidationError("End date must be after start date")

        if start_date < timezone.now().date():
            raise serializers.ValidationError("Start date cannot be in the past")

        ## lock this car row first
        vehicle = Vehicle.objects.select_for_update().get(pk=vehicle.pk)
        data['vehicle'] = vehicle  ## hand the fresh locked object to the view

        if not vehicle.is_active:
            raise serializers.ValidationError("This vehicle is not available for booking.")


        overlapping = Booking.objects.filter(
            vehicle=vehicle,
            status__in=[
                Booking.Status.PENDING,
                Booking.Status.CONFIRMED
            ],
            start_date__lt=end_date,
            end_date__gt=start_date,
        )

        if overlapping.exists():
            raise serializers.ValidationError(
                "This vehicle is already booked for these dates."
            )

        return data

    
class PaymentSerializer(serializers.ModelSerializer):
    booking_id = serializers.PrimaryKeyRelatedField(queryset=Booking.objects.all(),source='booking',write_only=True,)

    class Meta:
        model = Payment
        fields = [
            'id', 'booking', 'booking_id', 'amount',
            'payment_status', 'transaction_reference', 'created_at',
        ]
        read_only_fields = ['booking', 'created_at']