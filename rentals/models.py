from django.db import models
from django.utils.text import slugify
from django.conf import settings




class VehicleCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        verbose_name = "Vehicle Category"
        verbose_name_plural = "Vehicle Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Vehicle(models.Model):
    class Maintenance(models.TextChoices):
        AVAILABLE = 'Available', 'Available'
        IN_MAINTENANCE = 'In Maintenance', 'In Maintenance'

    vehicle_category = models.ForeignKey(VehicleCategory, on_delete=models.PROTECT, related_name='vehicles')
    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100,blank=True, null=True)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2, default=10.00)
    transmission_type = models.CharField(max_length=50, choices=[('Automatic', 'Automatic'), ('Manual', 'Manual')] , default='Automatic')
    fuel_type = models.CharField(max_length=50, choices=[('Petrol', 'Petrol'), ('Diesel', 'Diesel'), ('Electric', 'Electric'), ('Hybrid', 'Hybrid')], default='Petrol')
    mileage = models.PositiveIntegerField(blank=True, null=True)
    maintenance_status = models.CharField(max_length=50, choices=Maintenance.choices, default=Maintenance.AVAILABLE)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.brand} {self.model} ({self.vehicle_category.name})"

class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        CONFIRMED = 'Confirmed', 'Confirmed'
        CANCELLED = 'Cancelled', 'Cancelled'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    vehicle=models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name='bookings')

    start_date = models.DateField()
    end_date = models.DateField()
    total_cost = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes =[models.Index(fields=["vehicle", "start_date", "end_date"])]
        ordering=["-id"]

    def __str__(self):
        return f"Booking {self.id} - {self.user.username} - {self.vehicle.brand} {self.vehicle.model}"

class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        COMPLETED = 'Completed', 'Completed'
        FAILED = 'Failed', 'Failed'

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='payment')

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=50, choices=Status.choices, default=Status.PENDING)
    transaction_reference = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return f"Payment {self.id} - {self.booking.user.username} - {self.amount} - {self.payment_status}"

